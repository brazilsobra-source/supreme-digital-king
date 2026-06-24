# ---- Stages: build React frontend, then serve via Python/FastAPI ----

# Stage 1: React build
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend

# Install deps first (better caching)
COPY dashboard/frontend/package*.json ./
RUN npm install

# Build
COPY dashboard/frontend/ ./
RUN npm run build

# Stage 2: Python runtime
FROM python:3.11-slim
WORKDIR /app

# System deps (gcc commonly needed for some python wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend + core
COPY core/ ./core/
COPY god_units/ ./god_units/
COPY dashboard/ ./dashboard/
COPY beb_main.py ./beb_main.py
COPY config.yaml ./config.yaml

# Copy built frontend into dashboard/static
COPY --from=frontend-builder /app/frontend/dist ./dashboard/static

EXPOSE 8765

# Run FastAPI (FastAPI app is in dashboard/server.py)
CMD ["python3", "-m", "uvicorn", "dashboard.server:app", "--host", "0.0.0.0", "--port", "8765"]


