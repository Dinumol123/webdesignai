import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")  # must happen before the Config class reads the values
INSTANCE_DIR = BASE_DIR / "instance"


def _bool(name, default=False):
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    # Local testing uses a simple file database (SQLite). On the live server,
    # set DATABASE_URL to the MySQL database, e.g. mysql+pymysql://user:pass@host/mewije
    SQLALCHEMY_DATABASE_URI = (os.environ.get("DATABASE_URL")
                               or f"sqlite:///{(INSTANCE_DIR / 'mewije.db').as_posix()}")
    # Browser "first-time setup" page: only for the local practice copy (no DATABASE_URL).
    # On the live server (MySQL) it is always off; use the create-admin command there.
    BROWSER_FIRST_SETUP = not os.environ.get("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Uploads
    UPLOAD_FOLDER = BASE_DIR / "app" / "static" / "uploads"
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB per request
    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    IMAGE_MAX_SIDE = 1600

    # Sessions / cookies
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", False)  # True on the live HTTPS site
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    # On hosting behind a proxy (most Python hosts): true, so links Google sees use https://
    BEHIND_PROXY = _bool("BEHIND_PROXY", False)

    # Razorpay - TEST MODE ONLY. Keys come from .env. A live key (rzp_live_...)
    # is refused by app/payments.py, so real money can never be taken.
    RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "").strip()
    RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "").strip()
    RAZORPAY_API = "https://api.razorpay.com/v1"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8  # 8 hours

    # Login protection
    LOGIN_MAX_ATTEMPTS = 5
    LOGIN_LOCK_MINUTES = 15

    WTF_CSRF_TIME_LIMIT = None


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    WTF_CSRF_ENABLED = False
    # Fake keys: tests never use the real .env keys and never contact Razorpay.
    RAZORPAY_KEY_ID = "rzp_test_FAKEKEY000001"
    RAZORPAY_KEY_SECRET = "fake_test_secret"
    RAZORPAY_API = "https://razorpay.invalid/v1"
