# Mideos - Programmable AI Video Generation Engine
FROM python:3.11-slim

WORKDIR /app

# FFmpeg and deps for Manim
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml requirements.txt* ./
RUN pip install --no-cache-dir -e . 2>/dev/null || pip install --no-cache-dir -r requirements.txt

COPY . .
RUN pip install -e . 2>/dev/null || true

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

# Run API by default
CMD ["uvicorn", "mideos.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
