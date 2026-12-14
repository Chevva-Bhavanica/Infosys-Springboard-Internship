# Stage 1: Build the React + Vite frontend
FROM node:20-alpine AS frontend-builder

WORKDIR /frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./

ARG VITE_API_URL=/api
ENV VITE_API_URL=${VITE_API_URL}

RUN npm run build

# Stage 2: Python backend runtime serving API + built frontend
FROM python:3.13-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/app/.cache/huggingface \
    PORT=8000

WORKDIR /app

# System runtime dependencies for faiss-cpu / PyTorch OpenMP
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch (matching .venv) followed by backend dependencies
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch \
    && pip install --no-cache-dir -r requirements.txt

# Pre-cache embedding model for fast, reliable startup in deployment
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Copy backend source and historical RAG data
COPY backend/ ./

# Copy built frontend static assets
COPY --from=frontend-builder /frontend/dist ./static

# Ensure runtime dirs and historical bug SQLite DB exist (built from CSV if absent)
RUN mkdir -p uploads data/processed storage \
    && python -c "from pathlib import Path; import database; Path('data/processed/historical_bugs.db').exists() or database.create_database()"

EXPOSE 8000

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
