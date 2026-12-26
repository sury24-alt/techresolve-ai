FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 HF_HOME=/models

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
# The models are part of the image, so a server that wakes up does not download them again.
# The settings need these two values to load, but downloading does not use them.
RUN DATABASE_URL=unused JWT_SECRET=unused-unused-unused-unused-unused python -m app.download_models

# One thread and few memory pools suit a small server.
ENV HF_HUB_OFFLINE=1 MODEL_THREADS=1 MALLOC_ARENA_MAX=2
USER nobody
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
