from django.db import models, transaction
from phonenumber_field.modelfields import PhoneNumberField

from accounts.models.user import User
from catalog.models.product import Product
from utils.base_model import BaseModel
from utils.choices import OrderStatus, PaymentMethod, PaymentStatus


class ShippingAddress(BaseModel):
    full_name = models.CharField(max_length=100)
    phone_no = PhoneNumberField(region="IN")
    alternate_phone_no = PhoneNumberField(region="IN", blank=True, null=True)
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255)
    landmark = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.full_name} - ({self.city})"


class Order(BaseModel):
    """Order to model to hold user orders."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    shipping_address = models.ForeignKey(
        ShippingAddress,
        on_delete=models.PROTECT,
        related_name="order",
    )
    shipping_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(
        max_length=20, choices=OrderStatus.choices, default=OrderStatus.PENDING
    )
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)

    @transaction.atomic
    def restore_stock(self):
        """Restore stock for all products in this order."""

        for item in self.items.select_related("product"):
            product = item.product
            product.stock = product.stock + item.quantity
            product.save(update_fields=["stock"])


class OrderItem(BaseModel):
    """Individual items in a order."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, blank=True, null=True
    )
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)


class Payment(BaseModel):

    order = models.OneToOneField(
        Order, on_delete=models.CASCADE, related_name="payment"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    status = models.CharField(max_length=20, choices=PaymentStatus.choices)

    # If there will a online payment.
    razorpay_payment_link_id = models.CharField(max_length=120, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=120, blank=True, null=True)
