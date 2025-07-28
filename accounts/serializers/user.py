from django.contrib.auth.hashers import make_password
from rest_framework import serializers

from utils.token_handler import TokenHandler
from utils.validators import validate_password

from ..models.user import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "dob",
            "phone_no",
            "gender",
            "profile_image",
            "is_staff",
        ]

        extra_kwargs = {"password": {"write_only": True}}
        read_only_fields = [
            "id",
            "is_staff",
            "profile_image",
        ]

    def validate_password(self, password):
        validate_password(password)
        hash_password = make_password(password=password)
        return hash_password


class LogInSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate_refresh(self, value):
        TokenHandler.blacklist_refresh_token(value)
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate_new_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if str(attrs.get("new_password")) != str(attrs.get("confirm_password")):
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        return attrs


class UpdatePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate_current_password(self, value):
        user: User = self.context.get("request").user

        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate_new_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if str(attrs.get("current_password")) == str(attrs.get("new_password")):
            raise serializers.ValidationError(
                {"new_password": "New password cannot be same as the current password."}
            )
        if str(attrs.get("new_password")) != str(attrs.get("confirm_password")):
            raise serializers.ValidationError(
                {"confirm_password": "Confirm password should same as new password."}
            )
        return attrs


class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # fields = "__all__"
        exclude = ["password", "auth_provider", "user_permissions", "groups"]


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "dob",
            "phone_no",
            "gender",
        ]


class UserProfileImageUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["profile_image"]
        extra_kwargs = {"profile_image": {"write_only": True}}
