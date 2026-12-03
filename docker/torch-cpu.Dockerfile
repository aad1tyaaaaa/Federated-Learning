# Phase 0 benchmark / future client+server base image: Python + PyTorch CPU-only.
FROM python:3.12-slim
ENV PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# Pinned to the versions the Phase 0 image (fl6g-torch:p0) resolved to on 2026-12-03.
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0+cpu \
 && pip install numpy==2.5.5
