# Multi-Stage Dockerfile for SkillGap Analyzer Backend
# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /build

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Production
FROM python:3.11-slim as production

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    SQLITE_DB_PATH=/data/skillgap.db \
    PORT=8000

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /data \
    && chmod 777 /data

# Salin package Python ke /usr/local agar bisa diakses user non-root (HF Spaces)
COPY --from=builder /install /usr/local

# Salin kode aplikasi
COPY backend /app/backend
COPY frontend /app/frontend
COPY run.py /app/run.py
RUN chmod -R a+rX /app

# Healthcheck endpoint (mengikuti variabel lingkungan PORT dinamis)
HEALTHCHECK --interval=10s --timeout=5s --start-period=5s --retries=3 \
    CMD sh -c "curl -f http://localhost:${PORT:-8000}/health || exit 1"

EXPOSE 8000

CMD ["sh", "-c", "python -m uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
