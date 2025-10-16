#!/bin/sh
set -e

# Ensure media directory exists
mkdir -p /workspace/media

# Install dependencies (no-cache to keep image small)
pip install --no-cache-dir -r /workspace/app/requirements.txt

# Run scheduler (it will run worker.run_once periodically)
exec python /workspace/app/scheduler.py
