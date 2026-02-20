#!/bin/bash

echo "Starting setup..."

mkdir -p model

echo "Starting FastAPI server..."
gunicorn main:app \
  --workers 2 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:${PORT}
