"""Public example downloads; no planning workspace is required."""
from pathlib import Path, PurePosixPath
from urllib.parse import quote

import requests


def download_examples(
    path: str | Path = "features_examples",
    *,
    base_url: str | None = None,
    timeout: float = 120.0,
) -> Path:
    """Download examples to a chosen folder, preserving all existing files."""
    root = Path(path).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    if base_url is None:
        return root

    url = base_url.rstrip("/") + "/examples"
    response = requests.get(url + "/manifest.json", timeout=timeout)
    response.raise_for_status()
    examples = root
    targets = []
    for name in response.json()["files"]:
        # Validate the full manifest before writing any downloaded files.
        if not isinstance(name, str) or not name or "\\" in name or ":" in name:
            raise ValueError(f"Invalid example path: {name!r}")
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts or name == ".":
            raise ValueError(f"Invalid example path: {name!r}")
        target = examples.joinpath(*relative.parts)
        if not target.resolve().is_relative_to(examples):
            raise ValueError(f"Example path escapes destination: {name!r}")
        targets.append((name, target))
    for name, target in targets:
        if target.exists():
            continue
        response = requests.get(url + "/" + quote(name, safe="/"), timeout=timeout)
        response.raise_for_status()
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(response.content)
    return root

