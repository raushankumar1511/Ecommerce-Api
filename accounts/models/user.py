from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from utils.base_model import BaseModel
from utils.choices import AuthProvider, Gender


class User(AbstractUser, BaseModel):
    """User model for User Details"""

    email = models.EmailField(unique=True)
    dob = models.DateField(blank=True, null=True)
    phone_no = PhoneNumberField(region="IN", blank=True, null=True)
    profile_image = models.ImageField(upload_to="profile_images", blank=True, null=True)
    gender = models.CharField(
        max_length=20, blank=True, null=True, choices=Gender.choices
    )
    auth_provider = models.CharField(
        max_length=20, choices=AuthProvider.choices, default=AuthProvider.BASIC
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return f"{self.username} ({self.email})"
