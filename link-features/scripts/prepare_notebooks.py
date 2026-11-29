"""Install the service's SDK and download examples into a chosen folder."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://features:8080")
    parser.add_argument("--directory", default="./features_examples")
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")
    address = urlsplit(base_url)
    if address.scheme not in {"http", "https"} or not address.hostname:
        parser.error("--base-url must be an HTTP or HTTPS service URL")
    workspace = Path(args.directory).expanduser().resolve()
    print(f"Python: {sys.executable}\nDestination: {workspace}", flush=True)
    pip = [sys.executable, "-m", "pip"]

    # Select the SDK only from the service; install its dependencies using the
    # user's normal pip index (PyPI by default). The service hosts no dependencies.
    with TemporaryDirectory(prefix="cisei-sdk-install-") as temporary:
        command = pip + [
            "download", "--no-cache-dir", "--no-deps", "--only-binary=:all:",
            "--index-url", f"{base_url}/sdk/simple", "--dest", temporary,
        ]
        if address.scheme == "http":
            command += ["--trusted-host", address.hostname]
        subprocess.run(command + ["cisei-features-sdk>=0.1.1"], check=True)
        wheels = list(Path(temporary).glob("cisei_features_sdk-*.whl"))
        if len(wheels) != 1:
            raise RuntimeError("Expected exactly one features SDK wheel")
        subprocess.run(pip + [
            "install", "--upgrade", "--no-cache-dir", "--root-user-action=ignore",
            str(wheels[0]) + "[notebook]",
        ], check=True)

    # A fresh process imports the newly installed SDK, even after an upgrade.
    subprocess.run([
        sys.executable, "-c",
        "import sys; from cisei_features_sdk import download_examples, __version__; "
        "root = download_examples(sys.argv[1], base_url=sys.argv[2]); "
        "print('SDK:', __version__); print('Examples ready:', root); "
        ""
        "print('Notebooks:', root / 'notebooks')",
        str(workspace), base_url,
    ], check=True)


if __name__ == "__main__":
    main()
