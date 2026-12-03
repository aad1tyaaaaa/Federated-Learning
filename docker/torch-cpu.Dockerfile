# fl6g base image for server and clients: Python + PyTorch CPU-only + link-emulation tools.
FROM python:3.12-slim
ENV PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# Pinned to the versions the Phase 0 image (fl6g-torch:p0) resolved to on 2026-12-03.
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0+cpu \
 && pip install numpy==2.5.5
# Phase 1: tc/ping/iperf3 inside every FL container (netem on the container's own eth0),
# matplotlib for plots. Kept after the torch layer so the large layer stays cached.
RUN apt-get update \
 && apt-get install -y --no-install-recommends iproute2 iputils-ping iperf3 \
 && rm -rf /var/lib/apt/lists/*
RUN pip install matplotlib==3.11.2
WORKDIR /app
