from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views.address import AddressViewSet
from .views.user import (
    LoginView,
    LogoutView,
    PasswordResetConfirmView,
    RegisterView,
    ResetPasswordView,
    UpdatePasswordView,
    UserProfileImageUpdateView,
    UserProfileView,
    UserReadOnlyView,
    VerifyAccountView,
)

user_router = DefaultRouter()
user_router.register(r"users", UserReadOnlyView, basename="users")

# User address router
address_router = DefaultRouter()
address_router.register("addresses", AddressViewSet, basename="addresses")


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
        "auth/password-reset-confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
    path("auth/update-password/", UpdatePasswordView.as_view(), name="update-password"),
    path("users/me/", UserProfileView.as_view(), name="user-detail"),
    path(
        "users/me/profile-image/",
        UserProfileImageUpdateView.as_view(),
        name="profile-image-update",
    ),
    path("", include(user_router.urls)),
    path("", include(address_router.urls)),
]
