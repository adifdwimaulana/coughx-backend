FROM python:3.10-bullseye

WORKDIR /app

# System dependencies (for numpy/scipy/librosa)
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    libopenblas-dev \
    gfortran \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# ✅ Upgrade pip tools first
RUN pip install --upgrade pip setuptools wheel

# ✅ Preinstall numpy to avoid recompilation
RUN pip install --no-cache-dir numpy==1.26.4

# ✅ Install the rest of your deps
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
