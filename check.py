"""VÃ©rifie la configuration (utilisÃ© par install.bat et start.bat)."""
import secrets
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def prepare_env():
    env = ROOT / ".env"
    if not env.exists():
        shutil.copy(ROOT / ".env.example", env)
        print("Fichier .env crÃ©Ã© Ã  partir de .env.example.")
    text = env.read_text(encoding="utf-8-sig")
    if "SECRET_KEY=change_this_secret" in text:
        env.write_text(text.replace("SECRET_KEY=change_this_secret", "SECRET_KEY=" + secrets.token_hex(32)), encoding="utf-8")


def main():
    prepare_env()
    if "--env" in sys.argv:
        return 0
    from config import Config
    if not Config.GEMINI_API_KEY:
        print("INFO : XAI_API_KEY vide dans .env : les assistants IA sont dÃ©sactivÃ©s, le reste fonctionne.")
    try:
        from app.models.db import Database
        db = Database(Config.DATABASE_URL)
        db.one("SELECT COUNT(*) AS n FROM products")
        db.close()
    except Exception as exc:
        print(f"ERREUR : base inaccessible ({exc}).\n-> DÃ©marrez MySQL dans XAMPP, puis lancez install.bat.")
        return 1
    print("Configuration et base de donnÃ©es : OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

