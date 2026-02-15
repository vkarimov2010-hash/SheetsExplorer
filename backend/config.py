"""
Конфигурация Flask-приложения SheetsExplorer.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB

# CORS: разрешить фронт в разработке
CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
