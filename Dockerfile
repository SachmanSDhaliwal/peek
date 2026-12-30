# 1. Build the website.
FROM node:26-slim AS website
WORKDIR /website
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# 2. The app itself: Python, our backend and the built website. Node is left behind.
FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv
WORKDIR /app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY backend/app ./app
COPY --from=website /website/dist ./website
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 WEBSITE_FOLDER=/app/website

# Do not run as the all-powerful root user.
RUN useradd --system peek
USER peek

# Add any missing tables, then start.
CMD ["sh", "-c", "python -m app.create_tables && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
