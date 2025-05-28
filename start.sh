#!/bin/bash

echo "Starting setup..."

# Ensure model folder exists
mkdir -p model

echo "Starting FastAPI server..."
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:${PORT:-8000}
