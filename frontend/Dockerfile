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

EXPOSE 8501 

CMD ["streamlit", "run", "app/main.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]