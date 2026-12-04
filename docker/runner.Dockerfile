# syntax=docker/dockerfile:1.7
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive \
    PATH="/opt/venv/bin:${PATH}" \
    PUPPETEER_CACHE_DIR="/opt/pw-cache/puppeteer" \
    PYTHONUNBUFFERED=1

# Lightweight multimedia + headless Chromium runtime (no heavy Torch/Blender bloat)
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git jq ffmpeg sox libsndfile1 \
      libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 \
      libdrm2 libdbus-1-3 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 \
      libxrandr2 libgbm1 libasound2t64 libx11-6 libx11-xcb1 libxcb1 libxext6 libexpat1 libxshmfence1 \
      fonts-liberation fonts-dejavu-core fonts-noto-color-emoji fonts-inter \
      python3 python3-pip python3-venv \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt \
    && chmod -R a+rX /opt/venv

WORKDIR /opt/studio-cache
COPY package.json ./
RUN mkdir -p /opt/pw-cache/puppeteer \
    && npm install --no-audit --no-fund \
    && npx puppeteer browsers install chrome-headless-shell \
    && npm cache clean --force \
    && sha256sum package.json | awk '{print $1}' > /opt/studio-cache/package.sha256 \
    && chmod -R a+rX /opt/studio-cache /opt/pw-cache

RUN node -v && ffmpeg -version | head -n 1 && python3 -c "import numpy, PIL, edge_tts; print('PRODUCT_STUDIO_RUNNER_OK')"

WORKDIR /workspace
