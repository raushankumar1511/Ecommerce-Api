from django.db import transaction
from rest_framework import serializers

from ..models.address import Address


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
            # If the new address is marked as default, unset the previous default addresses for the user.
            if validated_data.get("is_default"):
                Address.objects.filter(user=request.user, is_default=True).update(
                    is_default=False
                )
            return super().create(validated_data)

    def update(self, instance, validated_data):
        with transaction.atomic():
            # If this address updated to default address then unset the previous default address before updating.
            if validated_data.get("is_default"):
                Address.objects.filter(user=instance.user, is_default=True).exclude(
                    id=instance.id
                ).update(is_default=False)
            return super().update(instance, validated_data)
