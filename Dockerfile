FROM ghcr.io/astral-sh/uv:0.13.9 AS uv
FROM python:3.11-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never INGENIERIA_DATA=/data XDG_CACHE_HOME=/data/.cache
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --extra copilot --no-install-project
COPY ingenieria ./ingenieria
RUN uv sync --locked --no-dev --extra copilot --no-editable && mkdir -p /data && chown -R 10001:10001 /data
USER 10001:10001
EXPOSE 8000
CMD ["/app/.venv/bin/ingenieria", "servir", "--host", "0.0.0.0"]
