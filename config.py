import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent

BOT_TOKEN     = os.getenv("BOT_TOKEN", "")
ADMIN_IDS     = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()]
DB_PATH       = BASE_DIR / os.getenv("DB_PATH", "data/gamevault.db")
DOWNLOAD_DIR  = BASE_DIR / os.getenv("DOWNLOAD_DIR", "downloads")
COOKIES_DIR   = BASE_DIR / os.getenv("COOKIES_DIR", "cookies")
LOCALES_DIR   = BASE_DIR / "locales"
LANGUAGE_DEFAULT = os.getenv("LANGUAGE_DEFAULT", "fa")
MAX_FILESIZE_MB  = int(os.getenv("MAX_FILESIZE_MB", "1900"))
RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "10"))
LOG_LEVEL     = os.getenv("LOG_LEVEL", "INFO")

TG_FILE_LIMIT = 50 * 1024 * 1024

for d in (DB_PATH.parent, DOWNLOAD_DIR, COOKIES_DIR):
    d.mkdir(parents=True, exist_ok=True)

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN not set in env")
