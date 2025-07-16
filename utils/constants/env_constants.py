import os

from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
FRONTEND_URL = os.getenv("FRONTEND_URL", "myecommerce.com")
# Database constants
DB_NAME = os.getenv("DB_NAME", "")
DB_USER = os.getenv("DB_USER", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "")
DB_PORT = os.getenv("DB_PORT", "")
REDIS_CACHE_URL = os.getenv("REDIS_CACHE_URL", "")

ACCOUNT_VERIFICATION_LINK_VALIDITY = int(
    os.getenv("ACCOUNT_VERIFICATION_LINK_VALIDITY")
)
PASSWORD_RESET_LINK_VALIDITY = int(os.getenv("PASSWORD_RESET_LINK_VALIDITY", "300"))

# email configurations
EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = os.getenv("EMAIL_PORT")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS")
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL")

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND")

MAX_LOG_FILE_SIZE = int(os.getenv("MAX_LOG_FILE_SIZE"))
LOG_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT"))
