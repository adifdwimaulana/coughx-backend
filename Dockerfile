# ===== STAGE 1: BUILDER =====
FROM python:3.10-bullseye AS builder

WORKDIR /app

# Install system deps required for scientific libs (build time only)
RUN apt-get update && apt-get install -y \
    build-essential \
    gfortran \
    libopenblas-dev \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip tools
RUN pip install --upgrade pip setuptools wheel

# Preinstall numpy to avoid rebuild
COPY requirements.txt .
RUN pip install --no-cache-dir numpy==1.26.4

# Install all deps into a target folder (for later copy)
RUN pip install --no-cache-dir -r requirements.txt --target /install

# ===== STAGE 2: RUNTIME =====
FROM python:3.10-slim-bullseye AS runtime

WORKDIR /app

# Install only runtime system libs (no compilers)
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /install /usr/local/lib/python3.10/site-packages

# Copy your app source
COPY app ./app

# Expose FastAPI port
EXPOSE 8000

# Non-root for safety (optional)
RUN useradd -m appuser
USER appuser

# Run app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
