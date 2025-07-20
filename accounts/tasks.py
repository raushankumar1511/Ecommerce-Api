import logging
from django.template.loader import render_to_string
from django.urls import reverse
from celery import shared_task
from django.conf import settings

from utils.constants.app_constants import BASE_DOMAIN
from utils.mail_service import EmailService
from utils.constants.env_constants import (
    ACCOUNT_VERIFICATION_LINK_VALIDITY,
    PASSWORD_RESET_LINK_VALIDITY,
)

logger = logging.getLogger("celery")


@shared_task
def send_account_verification_email(token: str, user_data: dict):
    logger.info(
        "Starting account verification email task for %s", user_data.get("email")
    )

    try:
        relative_url = reverse("verify-user", kwargs={"token": token})
        verification_url = f"{BASE_DOMAIN}{relative_url}"
        ttl = ACCOUNT_VERIFICATION_LINK_VALIDITY

        context = {
            "username": user_data.get("username"),
            "verification_url": verification_url,
            "expiry_minutes": ttl,
        }

        plain_message = f"Hello {user_data.get('username')},\nThank you for signing up. Please verify your email by clicking the button below:\n{verification_url}\nThis link expires in {ttl} minutes."
        html_content = render_to_string(
            "emails/auth/send_account_verification_mail.html", context=context
        )

        EmailService.send_mail(
            subject="Verify Your Account",
            recipient_list=[user_data.get("email")],
            html_message=html_content,
            plain_message=plain_message,
        )

        logger.info(
            "Account verification email sent successfully to %s", user_data.get("email")
        )
        return True
    except Exception as e:
        logger.error(
            "Failed to send account verification email to %s: %s",
            user_data.get("email"),
            str(e),
            exc_info=True,
        )
        return False


@shared_task
def send_password_reset_email(uid: str, token: str, email: str):
    """Send password reset link"""
    logger.info("Starting password reset email task for %s", email)

    try:
        reset_link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"

        ttl = PASSWORD_RESET_LINK_VALIDITY

        context = {"reset_url": reset_link, "expiry_minutes": ttl}

        subject = "Password Reset Request"
        plain_message = f"Click to reset your password:\n{reset_link}"
        html_content = render_to_string(
            "emails/auth/password_reset_link.html", context=context
        )

        EmailService.send_mail(
            subject=subject,
            recipient_list=[email],
            html_message=html_content,
            plain_message=plain_message,
        )

        logger.info("Password reset email sent successfully to %s", email)
        return True

    except Exception as e:
        logger.error(
            f"Failed to send password reset email to {email}: {str(e)}", exc_info=True
        )
        return False
