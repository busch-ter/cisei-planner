from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routes_geo_info import router as geo_info_router
from app.routes_auto import router as auto_router
from app.session import UserRuntime
from app.process_memory import read_process_memory
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.runtime = UserRuntime()
    yield


app = FastAPI(
    title="CISEI Link Features",
    description="Geographic and propagation link features, profiles, and building inspection.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(geo_info_router)
app.include_router(auto_router)

# --------------------------------------------------------------
# Home
# --------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "You shouldn't be here ... run, Run, RUN!!! or go to /docs, instead"}

@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}


@app.get("/runtime_status")
def runtime_status():
    return {
        "pid": os.getpid(),
        **read_process_memory(os.getpid()),
        "link_loaded": app.state.runtime.link is not None,
    }



