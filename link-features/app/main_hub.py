import asyncio
import socket
from typing import Dict
from fastapi import FastAPI, HTTPException, Header, Request
from pydantic import BaseModel
import time
import secrets
from contextlib import asynccontextmanager
import httpx
from fastapi.responses import StreamingResponse
from app.process_memory import read_process_memory
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from app.routes_sdk import router as sdk_router, notebook_setup_script
from app.routes_examples import router as examples_router

# Configuration
MAX_IDLE_SECONDS = 600  # 10 minutes
STARTUP_TIMEOUT_SECONDS = 120.0
STARTUP_CHECK_INTERVAL = 0.25

WORKER_SOFT_RSS_MB = 1000
WORKERS_RSS_LIMIT_MB = 3000
MEMORY_RETRY_AFTER_SECONDS = 1


worker_locks: Dict[str, asyncio.Lock] = {}
worker_start_lock = asyncio.Lock()
worker_admission_lock = asyncio.Lock()

# Registry structure: 
# user_id -> {"token": str, "port": Optional[int], "process": Optional[Process], "last_active": float}
user_registry: Dict[str, dict] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    reaper_task = asyncio.create_task(idle_worker_reaper())

    try:
        yield
    finally:
        reaper_task.cancel()

        await asyncio.gather(
            reaper_task,
            return_exceptions=True,
        )

        for user_id in list(user_registry.keys()):
            await stop_worker(user_id)

class RegisterResponse(BaseModel):
    user_id: str
    token: str

def get_worker_lock(user_id: str) -> asyncio.Lock:
    lock = worker_locks.get(user_id)

    if lock is None:
        lock = asyncio.Lock()
        worker_locks[user_id] = lock

    return lock

def find_free_port(start_port: int = 15000, max_attempts: int = 200) -> int:
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('127.0.0.1', port))
                return port
            except OSError:
                continue
    raise RuntimeError("No free ports available")

async def terminate_process(process, *, force: bool = False):
    if process.returncode is not None:
        await process.wait()
        return

    if force:
        try:
            process.kill()
        except ProcessLookupError:
            pass

        await process.wait()
        return

    try:
        process.terminate()
    except ProcessLookupError:
        await process.wait()
        return

    try:
        await asyncio.wait_for(process.wait(), timeout=5.0)
    except asyncio.TimeoutError:
        if process.returncode is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass

        await process.wait()

async def _start_worker_locked(user_id: str) -> int:
    async with worker_start_lock:
        port = find_free_port()

        process = await asyncio.create_subprocess_exec(
            "uvicorn",
            "app.main:app",
            "--host", "127.0.0.1",
            "--port", str(port),
            "--log-level", "error",
            stdout=asyncio.subprocess.DEVNULL,
            stderr=None,
        )

        published = False

        try:
            loop = asyncio.get_running_loop()
            deadline = loop.time() + STARTUP_TIMEOUT_SECONDS

            async with httpx.AsyncClient() as client:
                while loop.time() < deadline:
                    if process.returncode is not None:
                        await process.wait()
                        raise RuntimeError(
                            f"Worker exited during startup with code "
                            f"{process.returncode}"
                        )

                    try:
                        response = await client.get(
                            f"http://127.0.0.1:{port}/health",
                            timeout=1.0,
                        )

                        if response.status_code == 200:
                            data = user_registry[user_id]

                            data["port"] = port
                            data["process"] = process
                            data["last_active"] = time.time()
                            data["active_requests"] = 0
                            data["request_count"] = 0
                            data["memory"] = {}

                            published = True
                            return port

                    except (
                        httpx.ConnectError,
                        httpx.TimeoutException,
                    ):
                        pass

                    await asyncio.sleep(STARTUP_CHECK_INTERVAL)

            raise RuntimeError(
                f"Worker startup timed out after "
                f"{STARTUP_TIMEOUT_SECONDS:.0f} seconds "
                f"on port {port}"
            )

        finally:
            if not published:
                await terminate_process(process)

async def verify_token(user_id: str, x_token: str = Header(...)):
    """Dependency to validate user existence and token authenticity"""
    
    if user_id not in user_registry:
        raise HTTPException(status_code=404, detail="User not registered")
    if user_registry[user_id]["token"] != x_token:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user_id

async def _stop_worker_locked(
    user_id: str,
    *,
    force: bool = False,
    expected_process=None,
) -> bool:
    data = user_registry.get(user_id)

    if data is None:
        return False

    process = data.get("process")

    if process is None:
        return False

    if expected_process is not None and process is not expected_process:
        return False

    # Detach this worker before awaiting its termination.
    data["process"] = None
    data["port"] = None

    await terminate_process(process, force=force)
    return True

async def stop_worker(
    user_id: str,
    *,
    force: bool = False,
    expected_process=None,
) -> bool:
    async with get_worker_lock(user_id):
        return await _stop_worker_locked(
            user_id,
            force=force,
            expected_process=expected_process,
        )
    
async def stream_worker_response(
    user_id: str,
    expected_process,
    client: httpx.AsyncClient,
    response: httpx.Response,
):
    try:
        async for chunk in response.aiter_raw():
            yield chunk

    finally:
        try:
            await response.aclose()
        finally:
            try:
                await client.aclose()
            finally:
                data = user_registry.get(user_id)

                if (
                    data is None
                    or data.get("process") is not expected_process
                ):
                    return

                data["active_requests"] = max(
                    0,
                    data.get("active_requests", 1) - 1,
                )
                data["request_count"] = (
                    data.get("request_count", 0) + 1
                )
                data["last_active"] = time.time()

async def idle_worker_reaper():
    while True:
        await asyncio.sleep(30)
        now = time.time()

        for user_id in list(user_registry.keys()):
            async with get_worker_lock(user_id):
                data = user_registry.get(user_id)

                if data is None:
                    continue

                process = data.get("process")

                if (
                    process is not None
                    and process.returncode is None
                    and data.get("port") is not None
                    and data.get("active_requests", 0) == 0
                    and now - data.get("last_active", now) > MAX_IDLE_SECONDS
                ):
                    print(f"Reaping idle worker for user: {user_id}")

                    await _stop_worker_locked(
                        user_id,
                        expected_process=process,
                    )

def total_worker_rss_mb() -> float:
    total = 0.0

    for data in user_registry.values():
        process = data.get("process")

        if process is None or process.returncode is not None:
            continue

        memory = read_process_memory(process.pid)

        if memory.get("running", False):
            total += memory["rss_mb"]

    return total

# ---------------------------------------------------------
hub_app = FastAPI(title="CISEI Link Features Hub", lifespan=lifespan)
hub_app.add_api_route("/setup/prepare_notebooks.py", notebook_setup_script, methods=["GET"])
hub_app.include_router(sdk_router)
hub_app.include_router(examples_router)
hub_app.mount("/dist", StaticFiles(directory=Path(__file__).resolve().parents[1] / "dist"), name="dist")

@hub_app.get("/status")
async def hub_status():
    workers = []
    total_rss_mb = 0.0
    running_count = 0

    for user_id, data in user_registry.items():
        proc = data.get("process")

        if proc is None or proc.returncode is not None:
            workers.append({
                "user_id": user_id,
                "status": "stopped",
            })
            continue

        memory = read_process_memory(proc.pid)
        total_rss_mb += memory["rss_mb"]

        running_count += 1

        workers.append({
            "user_id": user_id,
            "status": "running",
            "pid": proc.pid,
            "port": data["port"],
            "active_requests": data.get("active_requests", 0),
            "request_count": data.get("request_count", 0),
            "idle_seconds": round(
                time.time() - data["last_active"],
                1,
            ),
            "soft_limit_mb": WORKER_SOFT_RSS_MB,
            **memory,
        })

    return {
        "hub": read_process_memory(),
        "worker_count": len(user_registry),
        "running_count": running_count,
        "total_worker_rss_mb": round(total_rss_mb, 1),
        "total_worker_rss_limit_mb": WORKERS_RSS_LIMIT_MB,
        "total_worker_rss_percent": round(
            100 * total_rss_mb / WORKERS_RSS_LIMIT_MB,
            1,
        ),
        "workers": workers,
    }

@hub_app.post("/register")
async def register_user(user_id: str):
    async with get_worker_lock(user_id):
        if user_id in user_registry:
            await _stop_worker_locked(user_id)
            token = user_registry[user_id]["token"]

        else:
            token = secrets.token_urlsafe(32)

        user_registry[user_id] = {
            "token": token,
            "port": None,
            "process": None,
            "last_active": time.time(),
            "active_requests": 0,
            "request_count": 0,
            "memory": {},
        }

    return {
        "user_id": user_id,
        "token": token,
        "status": "ready_for_provisioning",
    }

@hub_app.delete("/workers/{user_id}")
async def close_worker(
    user_id: str,
    x_token: str = Header(...),
):
    async with get_worker_lock(user_id):
        data = user_registry.get(user_id)

        if data is None:
            raise HTTPException(
                status_code=404,
                detail="User not registered",
            )

        if data["token"] != x_token:
            raise HTTPException(
                status_code=403,
                detail="Invalid token",
            )

        process = data.get("process")

        if process is None:
            return {
                "user_id": user_id,
                "status": "already_stopped",
            }

        await _stop_worker_locked(
            user_id,
            expected_process=process,
        )

        return {
            "user_id": user_id,
            "status": "stopped",
        }

@hub_app.api_route("/{user_id}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"], include_in_schema=False)
async def route_request(user_id: str, path: str, request: Request):
    # Manual Authentication and Debugging
    token = request.headers.get("X-Token")
    
    if not token:
        print(f"DEBUG: Missing X-Token for {user_id}. Headers: {dict(request.headers)}")
        raise HTTPException(status_code=401, detail="X-Token header missing")
    
    if user_id not in user_registry:
        raise HTTPException(status_code=404, detail="User not registered")
        
    if user_registry[user_id]["token"] != token:
        raise HTTPException(status_code=403, detail="Invalid token")

    user_data = user_registry[user_id]
    operation = path.strip("/")

    user_data["last_active"] = time.time()

    if operation == "set_link":
        async with worker_admission_lock:
            async with get_worker_lock(user_id):
                user_data = user_registry[user_id]
                process = user_data.get("process")

                # Clean up a worker that has already exited.
                if process is not None and process.returncode is not None:
                    await _stop_worker_locked(
                        user_id,
                        expected_process=process,
                    )
                    process = None

                worker_unavailable = (
                    user_data.get("port") is None
                    or process is None
                )

                # If this worker retained too much memory from the
                # previous link, recycle it before accepting a new link.
                if not worker_unavailable:
                    memory = read_process_memory(process.pid)

                    if not memory.get("running", False):
                        await _stop_worker_locked(
                            user_id,
                            expected_process=process,
                        )
                        process = None
                        worker_unavailable = True

                    elif memory["rss_mb"] >= WORKER_SOFT_RSS_MB:
                        print(
                            f"Recycling worker before new link: {user_id}, "
                            f"RSS={memory['rss_mb']:.1f} MiB"
                        )

                        await _stop_worker_locked(
                            user_id,
                            expected_process=process,
                        )
                        process = None
                        worker_unavailable = True

                # Check memory after any possible worker recycling.
                total_rss = total_worker_rss_mb()

                if total_rss >= WORKERS_RSS_LIMIT_MB:
                    raise HTTPException(
                        status_code=503,
                        detail="System busy; retry later",
                        headers={
                            "Retry-After": str(
                                MEMORY_RETRY_AFTER_SECONDS
                            )
                        },
                    )

                if worker_unavailable:
                    print(
                        f"DEBUG: Starting worker for {user_id} "
                        f"under lock protection."
                    )
                    await _start_worker_locked(user_id)

                user_data = user_registry[user_id]
                worker_port = user_data["port"]
                worker_process = user_data["process"]
                user_data["active_requests"] += 1

    else:
        async with get_worker_lock(user_id):
            user_data = user_registry[user_id]
            process = user_data.get("process")

            if process is not None and process.returncode is not None:
                await _stop_worker_locked(
                    user_id,
                    expected_process=process,
                )
                process = None

            worker_unavailable = (
                user_data.get("port") is None
                or process is None
            )

            if worker_unavailable:
                print(
                    f"DEBUG: Starting worker for {user_id} "
                    f"under lock protection."
                )
                await _start_worker_locked(user_id)

            user_data = user_registry[user_id]
            worker_port = user_data["port"]
            worker_process = user_data["process"]
            user_data["active_requests"] += 1

    url = f"http://127.0.0.1:{worker_port}/{path}"
    
    # Transparent Proxy Logic
    proxy_headers = {k: v for k, v in request.headers.items() if k.lower() != "host"}
    client = httpx.AsyncClient(timeout=600.0) # 10 minutes

    rp_req = client.build_request(
        method=request.method,
        url=url,
        headers=proxy_headers,
        params=request.query_params,
        content=request.stream()
    )


    try:
        rp_resp = await client.send(rp_req, stream=True)  

        return StreamingResponse(
            stream_worker_response(
                user_id,
                worker_process,
                client,
                rp_resp,
            ),
            status_code=rp_resp.status_code,
            headers=dict(rp_resp.headers),
        )        
       
    except httpx.RequestError as exc:
        current_data = user_registry.get(user_id)

        if (
            current_data is not None
            and current_data.get("process") is worker_process
        ):
            current_data["active_requests"] = max(
                0,
                current_data.get("active_requests", 1) - 1,
            )
            current_data["last_active"] = time.time()

        await client.aclose()

        raise HTTPException(
            status_code=502,
            detail=f"Worker error: {exc}",
        )

    except asyncio.CancelledError:
        current_data = user_registry.get(user_id)

        if (
            current_data is not None
            and current_data.get("process") is worker_process
        ):
            current_data["active_requests"] = max(
                0,
                current_data.get("active_requests", 1) - 1,
            )
            current_data["last_active"] = time.time()

        await client.aclose()
        raise

 

