from django.db import models


class Gender(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    OTHER = "other", "Other"


class AuthProvider(models.TextChoices):
    BASIC = "basic", "Basic"
    GOOGLE = "google", "Google"
