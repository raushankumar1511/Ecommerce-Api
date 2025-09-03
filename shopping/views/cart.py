from django.db import transaction
from rest_framework import mixins, permissions, status, views, viewsets
from rest_framework.response import Response

from shopping.serializers.cart import (
    CartItemCreateUpdateSerializer,
    CartSerializer,
)

from ..models.cart import Cart, CartItem


class CartView(views.APIView):
    """CartView returns the cart of a authenticated user."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart, _ = Cart.objects.prefetch_related(
            "items__product__product_catalogue__brand",
            "items__product__attribute_values",
        ).get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CartItemViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """
    CartItem Viewset to manage cart Item of the authenticated user Cart.
    - Create: Add product to user's cart.
    - Update: Updates the quantity of the cart item.
    - Destroy: Remove the item from the cart.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartItemCreateUpdateSerializer

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data["product"]
        quantity = serializer.validated_data["quantity"]

        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={"quantity": quantity}
        )

        if not created:
            # Check stock limit before increment
            if cart_item.quantity + quantity <= product.stock:
                cart_item.quantity += quantity
                cart_item.save()
                return Response(
                    {
                        "message": f"You already have this item in your cart, we have increased the quantity by {quantity}."
                    },
                    status=status.HTTP_200_OK,
                )
            else:
                return Response(
                    {
                        "message": "You already have this item in your cart with maximum available quantity."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return Response(
            self.serializer_class(cart_item).data, status=status.HTTP_201_CREATED
        )
