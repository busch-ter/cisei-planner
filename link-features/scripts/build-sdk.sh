#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python -m pip wheel --no-deps --wheel-dir dist ./client_sdk
