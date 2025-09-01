from django.db import models

from accounts.models.user import User
from catalog.models.product import ProductCatalogue
from utils.base_model import BaseModel


class WishList(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wishlist")
    product_catalogues = models.ManyToManyField(
        ProductCatalogue, blank=True, related_name="wishlists"
    )

    def add_item(self, product_catalogue):
        """Add an item to wishlist"""
        return self.product_catalogues.add(product_catalogue)

    def remove_item(self, product_catalogue):
        """Remove an item from wishlist."""
        return self.product_catalogues.remove(product_catalogue)

    def has_item(self, product_catalogue):
        """Check if product catalogue is in wishlist."""
        return self.product_catalogues.filter(id=product_catalogue.id).exists()
