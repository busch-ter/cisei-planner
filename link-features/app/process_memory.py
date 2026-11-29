# app/process_memory.py

import os


def read_process_memory(pid: int | None = None) -> dict[str, float | int | bool]:
    if pid is None:
        pid = os.getpid()

    result: dict[str, float | int | bool] = {
        "pid": pid,
        "running": True,
        "rss_mb": 0.0,
        "peak_rss_mb": 0.0,
        "swap_mb": 0.0,
    }

    fields = {
        "VmRSS:": "rss_mb",
        "VmHWM:": "peak_rss_mb",
        "VmSwap:": "swap_mb",
    }

    try:
        with open(f"/proc/{pid}/status", encoding="utf-8") as file:
            for line in file:
                parts = line.split()
                if not parts:
                    continue

                output_name = fields.get(parts[0])
                if output_name is not None:
                    result[output_name] = int(parts[1]) / 1024

    except FileNotFoundError:
        result["running"] = False

    return result
