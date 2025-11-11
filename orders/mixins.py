from django.db import models, transaction
from rest_framework import exceptions

from accounts.models.address import Address
from shopping.models.cart import Cart, CartItem
from utils.choices import OrderStatus

from .models import Order, OrderItem, ShippingAddress


class CheckoutMixin:
    def get_user_cart(self, user):
        try:
            return Cart.objects.prefetch_related(
                models.Prefetch(
                    "items", queryset=CartItem.objects.select_related("product")
                )
            ).get(user=user)
        except Cart.DoesNotExist:
            raise exceptions.ValidationError("Cart does not exist for this user.")

    def validate_user_cart(self, cart):
        cart_items = cart.items.all()

        if not cart_items.exists():
            raise exceptions.ValidationError("Cart is empty, please add items first.")

        messages = []
        for item in cart_items:
            available = item.product.stock
            if available == 0:
                messages.append(
                    f"Cart item {item.product.sku} is out of stock. Remove it to continue."
                )
            elif available < item.quantity:
                messages.append(
                    f"Cart item {item.product.sku} has only {available} left "
                    f"but you requested {item.quantity}. Adjust your cart."
                )
        if messages:
            raise exceptions.ValidationError(messages)

    def create_order_from_cart(
        self, user, shipping_address: Address, payment_method, cart
    ):
        """Convert a validated cart into an order and clear cart."""
        with transaction.atomic():
            # Creates the copy of the Address for the order shipping 
            new_shipping_address = ShippingAddress.objects.create(
                full_name=shipping_address.full_name,
                phone_no=shipping_address.phone_no,
                alternate_phone_no=shipping_address.alternate_phone_no,
                address_line_1=shipping_address.address_line_1,
                address_line_2=shipping_address.address_line_2,
                landmark=shipping_address.landmark,
                city=shipping_address.city,
                state=shipping_address.state,
                pincode=shipping_address.pincode,
            )
            order = Order.objects.create(
                user=user,
                total_amount=cart.total_price,
                shipping_address=new_shipping_address,
                payment_method=payment_method,
                status=OrderStatus.PENDING,
            )

            order_items = [
                OrderItem(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    unit_price=item.product.price,
                    total_price=item.product.price * item.quantity,
                )
                for item in cart.items.all()
            ]
            OrderItem.objects.bulk_create(order_items)

            # Decrease stock
            for item in cart.items.all():
                item.product.stock -= item.quantity
                item.product.save(update_fields=["stock"])

            # Clear cart
            cart.items.all().delete()

            return order
