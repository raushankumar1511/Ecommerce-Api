import uuid
import re

from django.core.validators import RegexValidator, MinLengthValidator
from rest_framework.serializers import ValidationError


username_validator = RegexValidator(
    regex=r"^[a-zA-Z0-9_.-]+$",
    message="Username must contain only letters, numbers, underscores, dots, or hyphens.",
    code="invalid_username",
)

phone_number_validator = RegexValidator(
    r"^\+91\d{10}$",  # Matches +91 followed by exactly 10 digits
    "Enter a valid phone number in the format: +91XXXXXXXXXX.",
)


def validate_password(value):
    """
    Validates the password with the following conditions:
    - Must be at least 8 characters long.
    - Must contain at least one letter.
    - Must contain at least one digit.
    - Must contain at least one special character.
    """

    min_length = 8
    errors = []

    if len(value) < min_length:
        errors.append("Password must be at least 8 characters long.")

    if not re.search(r"[a-zA-Z]", value):
        errors.append("Password must contain at least one letter.")

    if not re.search(r"\d", value):
        errors.append("Password must contain at least one digit.")

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", value):
        errors.append("Password must contain at least one special character.")

    if errors:
        raise ValidationError(errors)

    return value


def is_valid_uuid(value):
    try:
        uuid_obj = uuid.UUID(value)
        return True
    except ValueError:
        return False
