import uuid
import json
import logging

from rest_framework.exceptions import ValidationError
from django.core.cache import cache
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.hashers import make_password
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str

from accounts.tasks import send_password_reset_email
from utils.constants.env_constants import (
    ACCOUNT_VERIFICATION_LINK_VALIDITY,
    PASSWORD_RESET_LINK_VALIDITY,
)
from utils.validators import is_valid_uuid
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

        user = User.objects.filter(
            email=email, is_active=True, is_deleted=False
        ).first()

        if not user:
            logger.warning(f"Password reset attempted for non-existent email: {email}")
            return True

        rate_limit_key = f"password_reset_rate_limit:{user.id}"

        if cache.get(rate_limit_key):
            ttl = cache.ttl(rate_limit_key)
            minutes_remaining = int(ttl / 60) + 1
            logger.warning(
                f"Previous password reset request already in progress for: {email}"
            )
            raise ValidationError(
                f"Password reset already requested. Please try again after {minutes_remaining} minutes."
            )

        token = default_token_generator.make_token(user=user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        ttl_seconds = int(PASSWORD_RESET_LINK_VALIDITY)

        cache.set(rate_limit_key, True, timeout=ttl_seconds)

        send_password_reset_email.delay(uid=uid, token=token, email=email)

        return True

    @staticmethod
    def reset_password(uid: str, token: str, new_password):

        try:
            decoded_uid = force_str(urlsafe_base64_decode(uid))
        except Exception:
            logger.error(f"Invalid uid provided for password reset: {uid}")
            raise ValidationError("Invalid or expired reset link.")

        if not is_valid_uuid(decoded_uid):
            logger.error(f"Invalid UUID format after decoding uid: {decoded_uid}")
            raise ValidationError("Invalid or expired reset link.")

        user = User.objects.filter(
            id=decoded_uid, is_active=True, is_deleted=False
        ).first()

        if not user:
            logger.error(f"User not found for UUID: {decoded_uid}")
            raise ValidationError("Invalid or expired reset link.")

        if not default_token_generator.check_token(user, token):
            logger.error(f"Invalid token provided for user: {user.email}")
            raise ValidationError("Invalid or expired reset link.")

        user.set_password(new_password)
        user.save()

        rate_limit_key = f"password_reset_rate_limit:{user.id}"
        cache.delete(rate_limit_key)

        logger.info(f"Password reset successful for user: {user.email}")

        return user
