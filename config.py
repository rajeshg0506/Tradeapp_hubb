import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

KNOWN_INSECURE_SECRET_KEYS = {
    "",
    "dev-only-change-in-production",
    "replace-with-a-long-random-secret-key",
    "change-me",
    "secret",
}


class Config:
    """Application configuration loaded from environment variables."""

    FLASK_ENV = os.environ.get("FLASK_ENV", "development").strip().lower()
    IS_PRODUCTION = FLASK_ENV == "production"
    # Never allow Werkzeug debugger outside explicit development mode
    DEBUG = (FLASK_ENV == "development") and (
        os.environ.get("FLASK_DEBUG", "False").lower() in ("1", "true", "yes")
    )

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-in-production")
    SITE_URL = os.environ.get("SITE_URL", "http://127.0.0.1:5000").rstrip("/")
    SITE_NAME = "TradeApps Hub"
    SITE_TAGLINE = "Every Trading App. One Place."
    TRUSTED_PROXY_COUNT = int(os.environ.get("TRUSTED_PROXY_COUNT", "0"))

    # MySQL configuration
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", "3306"))
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "tradeapps_hub")
    MYSQL_POOL_SIZE = int(os.environ.get("MYSQL_POOL_SIZE", "5"))

    # Redis configuration (used for distributed rate limiting & dedupe)
    REDIS_URL = os.environ.get("REDIS_URL", "memory://").strip()
    DISABLE_RATE_LIMIT = False

    # Optional SMTP for review verification magic links
    SMTP_HOST = os.environ.get("SMTP_HOST", "").strip()
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "").strip()
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "no-reply@tradeappshub.example").strip()

    # File upload settings
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "images", "logos")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB max upload
    ALLOWED_LOGO_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "svg"}

    # Google AdSense settings
    ADSENSE_ENABLED = os.environ.get("ADSENSE_ENABLED", "False").lower() in ("1", "true", "yes")
    ADSENSE_PUBLISHER_ID = os.environ.get("ADSENSE_PUBLISHER_ID", "ca-pub-XXXXXXXXXXXXXXXX")
    ADSENSE_SLOT_HERO = os.environ.get("ADSENSE_SLOT_HERO", "")
    ADSENSE_SLOT_INFEED = os.environ.get("ADSENSE_SLOT_INFEED", "")
    ADSENSE_SLOT_DETAILS = os.environ.get("ADSENSE_SLOT_DETAILS", "")
    ADSENSE_SLOT_FOOTER = os.environ.get("ADSENSE_SLOT_FOOTER", "")

    # Market Strip Data Provider settings (1-5 minute cache TTL; disabled silently if missing/off)
    MARKET_DATA_ENABLED = os.environ.get("MARKET_DATA_ENABLED", "False").lower() in ("1", "true", "yes")
    MARKET_DATA_PROVIDER = os.environ.get("MARKET_DATA_PROVIDER", "twelvedata").strip().lower()
    MARKET_DATA_API_KEY = os.environ.get("MARKET_DATA_API_KEY", "").strip()
    COINGECKO_API_KEY = os.environ.get("COINGECKO_API_KEY", "").strip()
    MARKET_DATA_CACHE_SECONDS = max(60, min(300, int(os.environ.get("MARKET_DATA_CACHE_SECONDS", "180"))))

    # Session & Cookie security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = IS_PRODUCTION

    @classmethod
    def validate(cls) -> None:
        """Fail fast if production starts without a strong, non-default SECRET_KEY."""
        if cls.IS_PRODUCTION and not getattr(cls, "TESTING", False):
            key = (cls.SECRET_KEY or "").strip()
            if key in KNOWN_INSECURE_SECRET_KEYS or len(key) < 32:
                raise RuntimeError(
                    "Refusing to start in production: SECRET_KEY must be set to a random value of at least 32 characters."
                )


class TestConfig(Config):
    """Configuration overrides for automated tests."""

    TESTING = True
    IS_PRODUCTION = False
    DEBUG = False
    SECRET_KEY = "test-secret-key"
    REDIS_URL = "memory://"
    ADSENSE_ENABLED = False
    DISABLE_RATE_LIMIT = True
