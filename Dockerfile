# Use official Python 3.11 slim image
FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable stdout/stderr buffering
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .

# Upgrade pip and install Python dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy all project files into container
COPY . .

# Ensure artifact directories exist
RUN mkdir -p /app/ml_artifacts /app/data /app/app

# Expose the port Cloud Run will use
EXPOSE 8080

# Run FastAPI with uvicorn using the PORT environment variable
RUN chmod +x start.sh

# Default command
CMD ["python", "main.py"]
