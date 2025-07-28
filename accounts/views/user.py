from django.contrib.auth import authenticate
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.filters import UserFilter
from utils.logger import logger
from utils.token_handler import TokenHandler

from ..models.user import User
from ..serializers.user import (
    LogInSerializer,
    LogoutSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    UpdatePasswordSerializer,
    UserDetailSerializer,
    UserProfileImageUpdateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from ..services import UserService
from ..tasks import send_account_verification_email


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
                "message": "User registration request accepted. Please check your email to verify your account.",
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


class PasswordResetConfirmView(APIView):
    """View for confirming the password reset"""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uid = serializer.validated_data["uid"]
        token = serializer.validated_data["token"]
        new_password = serializer.validated_data["new_password"]

        try:

            user = UserService.reset_password(uid, token, new_password)

            return Response(
                {"message": "Your password has been reset successfully."},
                status=status.HTTP_200_OK,
            )
        except ValidationError as e:
            raise e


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
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = UserFilter
    ordering_fields = ["created_at"]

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
        with transaction.atomic():
            user.is_deleted = True
            user.is_active = False
            user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserProfileImageUpdateView(APIView):
    """View to update the profile image of User"""

    def patch(self, request):
        user = request.user
        serializer = UserProfileImageUpdateSerializer(instance=user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Profile image updated successfully."},
            status=status.HTTP_200_OK,
        )
