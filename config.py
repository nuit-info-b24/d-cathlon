
import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost/sport"
    )

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()

    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@kinetra.local")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    SESSION_COOKIE_SAMESITE = "Lax"
