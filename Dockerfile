FROM python:3.12-slim AS base
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 GW_ENV=prod
# Inside a container, Ollama running natively on the host is host.docker.internal, not localhost.
ENV GW_OLLAMA_BASE_URL=http://host.docker.internal:11434/v1
COPY pyproject.toml README.md ./
COPY src ./src
RUN uv sync --no-dev --extra otel
COPY config ./config
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8080
CMD ["uvicorn", "llm_gateway.main:app", "--host", "0.0.0.0", "--port", "8080", "--timeout-graceful-shutdown", "12"]
