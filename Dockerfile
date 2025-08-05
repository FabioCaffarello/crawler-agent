FROM python:3.12-slim as base

COPY --from=ghcr.io/astral-sh/uv:0.6.6 /uv /uvx/ /bin/

RUN apt-get update && apt-get install -y \
    git \
    gcc \
    curl \
    g++ \
    xvfb \
    xauth \
    libgl1-mesa-glx \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN update-ca-certificates

WORKDIR /app

COPY pyproject.toml pyproject.toml
COPY uv.lock uv.lock
RUN uv sync --locked

RUN uv run playwright install chromium --with-deps

ENV PYTHONPATH="src:tests:$PYTHONPATH"


RUN touch /root/.Xauthority \
    xauth generate :99 . trusted \
    xauth add :99 . $(mcookie)

ENV DISPLAY=:99 

COPY hack hack
COPY src src
COPY tests tests

ENTRYPOINT ["bash", "-c", "Xvfb :99 -screen 0 19920x1080x24 & uv run src/crawler_agent/cmd/main.py"]
