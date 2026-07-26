# Stage 1: Build virtual environment with uv
FROM python:3.14-slim AS builder

# Install uv binary from official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Enable bytecode compilation for faster startup
ENV UV_COMPILE_BYTECODE=1
# Copy dependency specification files first to leverage Docker layer caching
ENV UV_LINK_MODE=copy
ENV UV_PYTHON=/usr/local/bin/python3.14
ENV UV_PYTHON_DOWNLOADS=never
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

# Copy application source code and install project
COPY . /app
RUN chmod +x /app/start.sh

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# Stage 2: Minimal runtime image
FROM python:3.14-slim AS runner

WORKDIR /app

# Install git so git diff utilities work inside the container
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt-get/lists/*

# Copy virtual environment and app code from builder
COPY --from=builder /app /app

# Ensure python uses the virtual environment binaries
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

EXPOSE 8080
# Run Uvicorn directly using virtualenv binary
CMD ["/app/start.sh"]