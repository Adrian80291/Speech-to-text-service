# Base image PyTorch dengan dukungan ROCm.
# Ganti tag sesuai versi ROCm/PyTorch yang dipakai instance kamu.
FROM rocm/pytorch:latest

# Dependensi sistem untuk decoding audio.
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Pasang dependency Python (torch sudah ada di base image).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin kode aplikasi.
COPY app ./app
COPY scripts ./scripts

EXPOSE 8080

# Healthcheck sederhana.
HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 \
    CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8080/health').status==200 else 1)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
