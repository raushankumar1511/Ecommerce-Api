from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    VerifyAccountView,
    ResetPasswordView,
    PasswordResetTokenVerifyView,
    PasswordResetConfirmView,
    UpdatePasswordView,
    UserReadOnlyView,
    UserProfileView,
)

router = DefaultRouter()
router.register(r"users", UserReadOnlyView, basename="users")


urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path(
        "auth/verify-user/<str:token>/", VerifyAccountView.as_view(), name="verify-user"
    ),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/token-refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("auth/password-reset/", ResetPasswordView.as_view(), name="password-reset"),
    path(
        "auth/reset-password/<str:token>/verify/",
        PasswordResetTokenVerifyView.as_view(),
        name="reset-password-verify",
    ),
    path(
        "auth/reset-password-confirm/<str:token>/",
        PasswordResetConfirmView.as_view(),
        name="reset-password-confirm",
    ),
    path("auth/update-password/", UpdatePasswordView.as_view(), name="update-password"),
    path("users/me/", UserProfileView.as_view(), name="user-detail"),
    path("", include(router.urls)),
]
