import re
import uuid

from rest_framework.serializers import ValidationError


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


def normalize_string(string):
    """
    Normalize a string by removing extra spaces, special characters,
    and standardizing the format.
    """
    if not string:
        return ""

    # Convert to lowercase and trim whitespace
    normalized = string.lower().strip()

    # Replace multiple spaces, dashes, or special chars with a single space
    normalized = re.sub(r"[\s\-_]+", " ", normalized)

    # Remove any remaining non-alphanumeric chars (except spaces)
    normalized = re.sub(r"[^\w\s]", "", normalized)

    normalized = normalized.capitalize().strip()
    return normalized
