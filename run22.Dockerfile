# syntax=docker/dockerfile:1.4
#
# Runtime container — Ubuntu 22.04 with Python 3.13 and the egret Python
# deps installed into a venv. Consumes the pre-built `egret` binary from
# ./dist/egret (produced by docker/build22.Dockerfile --target export).
#
# Build context must be the repo root so ./dist/egret and apps/ are visible.
# See app-run/docker-compose.yml for the full build+run wiring.
#
# Usage (from repo root):
#   # 1. Produce the binary at ./dist/egret:
#   DOCKER_BUILDKIT=1 docker build -f docker/build22.Dockerfile \
#       --target export --output type=local,dest=./dist .
#
#   # 2. Bring the stack up (app + postgres):
#   docker compose -f app-run/docker-compose.yml up --build

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Etc/UTC \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    PATH="/app/.venv/bin:${PATH}" \
    VIRTUAL_ENV="/app/.venv"

# ── Runtime system dependencies ──────────────────────────────────────────────
# libpython3.13 is needed because the binary links against it (pyo3).
# ca-certificates + libssl3 for TLS; tzdata for chrono; netcat for healthchecks.
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        gnupg \
        libffi8 \
        libssl3 \
        netcat-openbsd \
        software-properties-common \
        tzdata \
    && rm -rf /var/lib/apt/lists/*

# ── Python 3.13 runtime via deadsnakes PPA ───────────────────────────────────
RUN add-apt-repository -y ppa:deadsnakes/ppa \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        libpython3.13 \
        python3.13 \
        python3.13-venv \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Python venv & dependencies ───────────────────────────────────────────────
# Copied first so dep installs cache independently of the binary.
COPY apps/egret/requirements.txt apps/egret/requirements.txt
RUN python3.13 -m venv /app/.venv \
    && /app/.venv/bin/pip install --no-cache-dir --upgrade pip \
    && /app/.venv/bin/pip install --no-cache-dir -r apps/egret/requirements.txt \
    && /app/.venv/bin/pip install --no-cache-dir --force-reinstall cffi cryptography

# ── App assets (configuration/apps/secrets are mounted via compose) ──────────
# Provide sensible defaults inside the image; compose volumes override them.
COPY apps/ /app/apps/
COPY pydomain/ /app/pydomain/
COPY configuration/ /app/configuration/

# ── Install the pre-built egret binary ───────────────────────────────────────
# Binary must live at the same level as `apps/` so genesis_path resolution
# (./apps relative to cwd=/app) works.
COPY dist/egret /app/egret
RUN chmod +x /app/egret

EXPOSE 8080

ENTRYPOINT ["/app/egret"]
