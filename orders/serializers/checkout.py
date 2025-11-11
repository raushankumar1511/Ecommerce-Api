from rest_framework import serializers

from accounts.models.address import Address
from utils.choices import PaymentMethod


class CheckOutSerializer(serializers.Serializer):
    shipping_address = serializers.PrimaryKeyRelatedField(
        queryset=Address.objects.all()
    )
    payment_method = serializers.ChoiceField(choices=PaymentMethod.choices)

    def validate_shipping_address(self, shipping_address):
        request = self.context.get("request")

        if shipping_address.user != request.user:
            raise serializers.ValidationError("This address not belong to you.")
        return shipping_address
