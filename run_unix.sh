#!/usr/bin/env bash
# ==============================================================================
# EduPredict AI - Universal Linux/macOS Launch Script
# ==============================================================================

set -e

if [ ! -d "venv" ]; then
    echo "[INFO] Creating virtual environment..."
    python3 -m venv venv
    ./venv/bin/python -m pip install --upgrade pip
    ./venv/bin/pip install -r requirements.txt --prefer-binary
fi

if [ ! -f ".env" ]; then
    cp .env.example .env
fi

./venv/bin/python manage.py migrate
echo "Starting Django server on http://localhost:8001/ ..."
./venv/bin/python manage.py runserver 0.0.0.0:8001
