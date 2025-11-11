from rest_framework import serializers

from catalog.serializers.product import ProductSerializer

from ..models import Order, OrderItem, Payment, ShippingAddress


class ShippingAddress(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        exclude = ("id", "created_at", "updated_at", "is_deleted")

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True,
        fields=(
            "id",
            "sku",
            "product_catalogue",
            # "attribute_values",
            "image",
        ),
    )
    class Meta:
        model = OrderItem
        fields = ("quantity", "unit_price", "total_price", "product")

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = (
            "amount",
            "payment_method",
            "status",
        )
        
class OrderListSerializer(serializers.ModelSerializer):
    shipping_address = ShippingAddress(read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "total_amount",
            "status",
            "shipping_address",
            "payment_method",
        )
        
class OrderDetailSerializer(serializers.ModelSerializer):
    shipping_address = ShippingAddress(read_only=True)
    items = OrderItemSerializer(read_only=True, many=True)
    payment = PaymentSerializer(read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "total_amount",
            "status",
            "shipping_address",
            "payment_method",
            "items",
            "payment",
        )
