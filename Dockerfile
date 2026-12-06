FROM python:3.11-slim

WORKDIR /app

# Copy the uv binary from uv's official image, pinned to the same version used locally
COPY --from=ghcr.io/astral-sh/uv:0.7.17 /uv /uvx /bin/

# Dependency files first, so this layer is reused when only app code changes
COPY pyproject.toml uv.lock ./

# UV_NO_CACHE=1 applies to this one command only, so uv's download cache isn't saved in the image
RUN UV_NO_CACHE=1 uv sync --no-dev --locked

# Download the embedding model at build time, so containers start without fetching it
RUN uv run --no-sync python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY app/ app/

EXPOSE 8001

# 0.0.0.0 makes it accessible outside the container. 8001 specifies the listening port
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
