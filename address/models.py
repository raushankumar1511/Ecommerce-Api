from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from utils.base_model import BaseModel
from accounts.models import User
from utils.choices import AddressType


class Address(BaseModel):
    """Address model for keeping user addresses."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    full_name = models.CharField(max_length=100)
    phone_no = PhoneNumberField(region="IN")
    alternate_phone_no = PhoneNumberField(region="IN", blank=True, null=True)
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255)
    landmark = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    address_type = models.CharField(max_length=20, choices=AddressType.choices)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} - {self.address_type} ({self.city})"
