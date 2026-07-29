"""
Configuration file for AI Healthcare Assistant
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ======================================================
# Hugging Face Token
# ======================================================

HF_TOKEN = os.getenv("HF_TOKEN")


# ======================================================
# Default Model
# ======================================================

MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"


# ======================================================
# Generation Settings
# ======================================================

MAX_NEW_TOKENS = 300

TEMPERATURE = 0.3

TOP_P = 0.9

DO_SAMPLE = True


# ======================================================
# Flask App Settings
# ======================================================

SECRET_KEY = os.getenv("SECRET_KEY", "mediassist-dev-secret-key-2024")

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")

ALLOWED_EXTENSIONS = {"txt", "pdf", "md", "csv"}

MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload


# ======================================================
# Chat History Settings
# ======================================================

HISTORY_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat_history")

MAX_HISTORY_FILES = 100


# ======================================================
# Theme Settings
# ======================================================

DEFAULT_THEME = "dark"  # dark, light, system

VALID_THEMES = ["dark", "light", "system"]


# ======================================================
# Server Settings
# ======================================================

HOST = "127.0.0.1"

PORT = 5000

DEBUG = True
