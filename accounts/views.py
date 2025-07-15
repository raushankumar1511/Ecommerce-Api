from rest_framework import status, viewsets
from rest_framework.generics import RetrieveUpdateDestroyAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.exceptions import ValidationError
from django.core.cache import cache
from django.contrib.auth import authenticate

from .tasks import send_account_verification_email
from .serializers import (
    LogoutSerializer,
    UpdatePasswordSerializer,
    UserSerializer,
    LogInSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    UserDetailSerializer,
    UserUpdateSerializer,
)
from .models import User
from .services import UserService
from utils.token_handler import TokenHandler
from utils.logger import logger


class RegisterView(APIView):
    """Register view for new user registration"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_data = serializer.validated_data

        token = UserService.save_user_data(user_data=user_data)
        send_account_verification_email.delay(token=token, user_data=user_data)

        return Response(
            {
                "message": f"User registration request accepted. Please check your email to verify your account.",
            },
            status=status.HTTP_202_ACCEPTED,
        )


class VerifyAccountView(APIView):
    """Handles email link verification for account creation"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, token):
        logger.info(f"Received account verification request with token: {token}")

        try:
            if UserService.verify_user_by_token(token):
                return Response(
                    {"message": "Your account has been verified successfully."},
                    status=status.HTTP_200_OK,
                )
            else:
                return Response(
                    {"error": "Account verification failed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        except ValidationError as e:
            raise e


class LoginView(APIView):
    """View for the user login"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LogInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data

        email = validated_data.get("email")
        password = validated_data.get("password")

        user = authenticate(email=email, password=password)

        if not user:
            return Response(
                {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
            )
        tokens = TokenHandler.generate_tokens_for_user(user=user)
        return Response(tokens, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """View for the user logout"""

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            {"message": "Successfully logged out."},
            status=status.HTTP_200_OK,
        )


class ResetPasswordView(APIView):
    """View for reset password"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        try:
            UserService.send_password_reset_link(email=email)
        except ValidationError as e:
            raise e

        return Response(
            {"message": "Password reset link has been sent to your email."},
            status=status.HTTP_200_OK,
        )


class PasswordResetTokenVerifyView(APIView):
    """View to verify the password reset token"""

    authentication_classes = []
    permission_classes = []

    def get(self, request, token):
        user = UserService.verify_reset_password_token(token)
        if not user:
            return Response(
                {"error": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {"message": "Token is valid."},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    """View for confirming the password reset"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request, token):
        user = UserService.verify_reset_password_token(token)
        if not user:
            return Response(
                {"error": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_password = serializer.validated_data["new_password"]
        user.set_password(new_password)
        user.save()

        # Cleanup: remove keys from cache
        cache.delete(f"password_reset_token:{token}")
        cache.delete(f"password_reset:{user.id}")

        return Response(
            {"message": "Your password has been reset successfully."},
            status=status.HTTP_200_OK,
        )


class UpdatePasswordView(APIView):
    """View for updating the user's password"""

    def post(self, request):
        serializer = UpdatePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        user: User = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response(
            {"message": "Your password has been updated successfully."},
            status=status.HTTP_200_OK,
        )


class UserReadOnlyView(viewsets.ReadOnlyModelViewSet):
    """Admin-only access to list and retrieve users"""

    queryset = User.objects.filter(is_deleted=False)
    permission_classes = [IsAdminUser]

    def get_serializer_class(self):
        if self.action == "list":
            return UserSerializer
        elif self.action == "retrieve":
            return UserDetailSerializer


class UserProfileView(APIView):
    """View for get, update and delete own profile"""

    def get(self, request):
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        instance = request.user
        serializer = UserUpdateSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        updated_serializer = UserDetailSerializer(instance)
        return Response(updated_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request):
        user = request.user
        user.is_deleted = True
        user.is_active = False
        user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
