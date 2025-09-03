from rest_framework import serializers

from catalog.serializers.product import ProductSerializer

from ..models.cart import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(
        read_only=True,
        fields=(
            "id",
            "price",
            "stock",
            "product_catalogue",
            "attribute_values",
            "image",
        ),
    )
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = CartItem
        fields = ["id", "quantity", "total_price", "product"]


class CartSerializer(serializers.ModelSerializer):
    """Cart serailizer for displaying the cart of the user with all cart items."""

    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = Cart
        fields = ["id", "total_price", "total_quantity", "items"]


class CartItemCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating cart item with validation."""

    quantity = serializers.IntegerField(required=True, min_value=1)

    class Meta:
        model = CartItem
        fields = ["id", "product", "quantity"]
        read_only_fields = ["id"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If we're updating, make product read-only
        if self.instance is not None:
            self.fields["product"].read_only = True

    def validate(self, attrs):
        product = self.instance.product if self.instance else attrs.get("product")
        quantity = attrs.get(
            "quantity", self.instance.quantity if self.instance else None
        )
        if product and quantity and quantity > product.stock:
            raise serializers.ValidationError(
                {
                    "quantity": f"Requested quantity exceeds available stock, Only {product.stock} items available ."
                }
            )
        return attrs
