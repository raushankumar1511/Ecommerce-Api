import logging
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework.exceptions import ValidationError


class TokenHandler:
    """
    Utility class to handle token-related operations.
    """

    @staticmethod
    def generate_tokens_for_user(user):
        """
        Generate access and refresh tokens for a user.
        """
        refresh = RefreshToken.for_user(user)

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    @staticmethod
    def blacklist_refresh_token(refresh_token):
        """
        Blacklist a given refresh token.
        """
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError as e:
            raise ValidationError("Invalid refresh token")
