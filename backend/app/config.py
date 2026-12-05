import os
from pathlib import Path
from dotenv import load_dotenv

# Load the .env file from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)


def get_settings() -> dict:
    return {
        "gemini_api_key": os.getenv("GEMINI_API_KEY", "").strip(),
        "gemini_model": os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip(),
        "frontend_origin": os.getenv("FRONTEND_ORIGIN", "http://127.0.0.1:5173").strip(),
        "max_pages": min(max(int(os.getenv("MAX_PAGES", "25")), 1), 25),
        "timeout": min(max(float(os.getenv("REQUEST_TIMEOUT_SECONDS", "8")), 1), 30),
    }
