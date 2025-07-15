import uuid
import json
import logging

from rest_framework.exceptions import ValidationError
from django.core.cache import cache
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.hashers import make_password

from accounts.tasks import send_password_reset_email
from utils.constants.env_constants import (
    ACCOUNT_VERIFICATION_LINK_VALIDITY,
    PASSWORD_RESET_LINK_VALIDITY,
)
from .models import User

logger = logging.getLogger("django")


class UserService:
    @staticmethod
    def save_user_data(user_data: dict):

        email = user_data.get("email")
        signup_key = f"user_signup:{email}"

        if signup_key in cache:
            ttl = cache.ttl(signup_key)
            minutes_remaining = int(ttl / 60) + 1
            logger.warning(f"Registration already in progress for: {email}")
            raise ValidationError(
                f"User Registration of user with email {email} is alreday in progress, check your email for verification or try again after {minutes_remaining} minutes."
            )

        user_data["password"] = make_password(user_data["password"])

        token = str(uuid.uuid4())
        user_verfication_key = f"user_verification_token:{token}"
        ttl_seconds = int(ACCOUNT_VERIFICATION_LINK_VALIDITY)

        cache.set(signup_key, user_verfication_key, timeout=ttl_seconds)
        cache.set(user_verfication_key, json.dumps(user_data), timeout=ttl_seconds)

        return token

    @staticmethod
    def verify_user_by_token(token: str) -> bool:
        user_verification_key = f"user_verification_token:{token}"

        json_data = cache.get(user_verification_key)

        if not json_data:
            logger.warning(f"Invalid or expired token: {token}")
            raise ValidationError(
                {"error": ["Invalid or expired token, please sign up again."]}
            )

        try:
            user_data = json.loads(json_data)
            user = User.objects.create(**user_data)

            # Cleanup: remove keys from cache
            email = user_data.get("email")
            cache.delete(user_verification_key)
            cache.delete(f"user_signup:{email}")

            logger.info(f"Account created successfully for: {email}")
            return True

        except Exception as e:
            logger.error(f"Failed to verify user with token {token}: {str(e)}")
            raise ValidationError("Account verification failed. Please try again.")

    @staticmethod
    def send_password_reset_link(email: str) -> bool:
        user = User.objects.get(email=email)

        cache_key = f"password_reset:{user.id}"

        if cache_key in cache:
            ttl = cache.ttl(cache_key)
            minutes_remaining = int(ttl / 60) + 1
            logger.warning(f"Password reset already requested for: {email}")
            raise ValidationError(
                f"Password reset for user with email {email} is already in progress, please try again after {minutes_remaining} minutes."
            )

        token = default_token_generator.make_token(user=user)

        ttl_seconds = int(PASSWORD_RESET_LINK_VALIDITY)
        password_reset_key = f"password_reset_token:{token}"

        cache.set(password_reset_key, user.id, timeout=ttl_seconds)
        cache.set(cache_key, str(token), timeout=ttl_seconds)

        send_password_reset_email.delay(token=token, email=email)

        return True

    @staticmethod
    def verify_reset_password_token(token: str):

        password_reset_key = f"password_reset_token:{token}"

        user_id = cache.get(password_reset_key)

        if not user_id:
            return False

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            logger.error(f"User with ID {user_id} does not exist.")
            return False

        if not default_token_generator.check_token(token=token, user=user):
            return False

        return user
