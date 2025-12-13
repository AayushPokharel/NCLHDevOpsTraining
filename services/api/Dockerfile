FROM python:3.12-slim

# Prevent Python from writing pyc files & buffer stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Install system dependencies (minimal, safe for workshops)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency file first (Docker layer caching)
COPY requirements.txt .

# Upgrade pip & install Python deps
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Expose ports (documentation only; compose handles mapping)
EXPOSE 8000 8001 8002

# Run the app
CMD ["python", "app.py"]
