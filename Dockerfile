FROM python:3.11-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.7.17 /uv /uvx /bin/

COPY pyproject.toml uv.lock README.md ./

RUN ENV UV_NO_CACHE=1 uv sync --no-dev --locked

RUN uv run --no-sync python -c "import SentenceTransformer 'all-MiniLM-L6-v2'"

COPY app/ app/

EXPOSE 8001

# 0.0.0.0 makes it accessible outside the container. 8001 specifies the listening port
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
