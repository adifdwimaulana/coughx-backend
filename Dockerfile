# Use a stable, full-featured base (faster than slim for ML libs)
FROM python:3.10-bullseye AS base

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for caching)
COPY requirements.txt .

# ✅ Upgrade pip and preinstall numpy (to avoid source build issues)
RUN pip install --upgrade pip setuptools wheel \
 && pip install --no-cache-dir numpy==1.26.4 \
 && pip install --no-cache-dir -r requirements.txt

# Copy your app source code
COPY app ./app

# Expose the FastAPI port
EXPOSE 8000

# Run FastAPI app via Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
