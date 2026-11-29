FROM python:3.12.14-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        g++ \
        gcc \
        libgdal-dev \
        gdal-bin \
        python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspaces/link-features

COPY requirements/ ./requirements/

RUN python3 -m pip install \
    -r requirements/runtime-recovered.txt \
    -c requirements/constraints-recovered.txt

COPY cisei_lib/ ./cisei_lib/

RUN python3 -m pip install \
    -e ./cisei_lib \
    -c requirements/constraints-recovered.txt

COPY app/ ./app/
COPY client_sdk/ ./client_sdk/
COPY examples/ ./examples/
COPY scripts/ ./scripts/

RUN python3 -m pip wheel \
    --no-deps \
    --wheel-dir dist \
    ./client_sdk

RUN python3 -m pip check

EXPOSE 8080

CMD ["python3", "-m", "uvicorn", "app.main_hub:hub_app", "--host", "0.0.0.0", "--port", "8080"]
