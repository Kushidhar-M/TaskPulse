#Base Image
FROM python:3.14.3-slim

#Install uv 
COPY --from=ghcr.io/astral-sh/uv:0.10.4 /uv /uvx /bin/

#enviromnet variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

COPY pyproject.toml uv.lock /app/

RUN uv sync --frozen --no-cache --no-install-project

COPY . . 

RUN uv sync --frozen --no-cache

EXPOSE 8000

CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]