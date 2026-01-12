#!/bin/bash

# Скрипт для запуска сервера с использованием виртуального окружения
cd "$(dirname "$0")/.."
source .venv/bin/activate
cd server
uvicorn app:app --reload --host 127.0.0.1 --port 8000

