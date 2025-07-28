import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    # Frontend URL
    FRONTEND_URL = os.getenv("FRONTEND_URL", "myecommerce.com")
    BASE_DOMAIN = os.getenv("BASE_DOMAIN")

    # in days
    REFRESH_TOKEN_LIFETIME = int(os.getenv("REFRESH_TOKEN_LIFETIME"))
    # in seconds
    ACCESS_TOKEN_LIFETIME = int(os.getenv("ACCESS_TOKEN_LIFETIME"))

    # Database configs
    DB_NAME = os.getenv("DB_NAME", "")
    DB_USER = os.getenv("DB_USER", "")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_HOST = os.getenv("DB_HOST", "")
    DB_PORT = os.getenv("DB_PORT", "")

    # Redis Cache URL
    REDIS_CACHE_URL = os.getenv("REDIS_CACHE_URL", "")

    # Account and Password Reset Link Validity
    ACCOUNT_VERIFICATION_LINK_VALIDITY = int(
        os.getenv("ACCOUNT_VERIFICATION_LINK_VALIDITY")
    )
    PASSWORD_RESET_LINK_VALIDITY = int(os.getenv("PASSWORD_RESET_LINK_VALIDITY"))

    # Email configurations
    EMAIL_HOST = os.getenv("EMAIL_HOST")
    EMAIL_PORT = os.getenv("EMAIL_PORT")
    EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS")
    EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
    EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
    DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL")

    # Celery configurations
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND")

    # Logging configurations
    MAX_LOG_FILE_SIZE = int(
        os.getenv("MAX_LOG_FILE_SIZE", 5242880)
    )  # Default to 5MB if not set (5 * 1024 * 1024)
    LOG_BACKUP_COUNT = int(
        os.getenv("LOG_BACKUP_COUNT", 3)
    )  # Default to 3 backups if not set
