from django.db import models

from accounts.models.user import User
from catalog.models.product import Product
from utils.base_model import BaseModel


class Cart(BaseModel):
    """Model for Users cart"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cart")

    def __str__(self):
        return f"Cart of {self.user.email}"

    @property
    def total_price(self):
        return sum(item.total_price for item in self.items.all())

    @property
    def total_quantity(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(BaseModel):
    """Model for the Items inside a cart."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="cart_items"
    )
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"], name="unique_cart_product"
            )
        ]

    def __str__(self):
        return f"CartItem {self.product.sku}, Quantity: {self.quantity}"

    @property
    def total_price(self):
        return self.product.price * self.quantity
