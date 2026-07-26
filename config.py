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