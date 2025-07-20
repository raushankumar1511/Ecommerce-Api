from rest_framework import serializers
from django.db import transaction

from .models import Address


class AddressSerializer(serializers.ModelSerializer):
    """Address serializer for validation the address data"""

    class Meta:
        model = Address
        fields = [
            "id",
            "user",
            "full_name",
            "phone_no",
            "alternate_phone_no",
            "address_line_1",
            "address_line_2",
            "landmark",
            "city",
            "state",
            "pincode",
            "address_type",
            "is_default",
        ]
        read_only_fields = [
            "id",
            "user",
        ]

    def create(self, validated_data):
        request = self.context["request"]
        validated_data["user"] = request.user
        with transaction.atomic():
            if validated_data["is_default"]:
                Address.objects.filter(user=request.user, is_default=True).update(
                    is_default=False
                )
            return super().create(validated_data)

    def update(self, instance, validated_data):
        with transaction.atomic():
            if validated_data.get("is_default"):
                Address.objects.filter(user=instance.user, is_default=True).exclude(
                    id=instance.id
                ).update(is_default=False)
            return super().update(instance, validated_data)
