FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for audio processing (pydub/ffmpeg)
RUN apt-get update && \
    apt-get install -y ffmpeg libsm6 libxext6 && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose FastAPI port
EXPOSE 8007

# Default command for API
CMD ["uvicorn", "fieldpulse.api.agentos_routes:router", "--host", "0.0.0.0", "--port", "8007"]
