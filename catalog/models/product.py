from django.db import models
from django.db.models.query import Q

from utils.base_model import BaseModel

from .category import Attribute, AttributeValue, Category


class ProductBrand(BaseModel):
    """ProductBrand model to store products brands."""

    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class ProductCatalogue(BaseModel):
    """Product catalogue model to store basic information of a product."""

    title = models.CharField(max_length=255)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="products"
    )
    brand = models.ForeignKey(
        ProductBrand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    description = models.TextField()
    metadata = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.title}"


class Product(BaseModel):
    """Product Variant model to store the various variant of a product"""

    product_catalog = models.ForeignKey(
        ProductCatalogue, on_delete=models.CASCADE, related_name="variants"
    )
    sku = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.product_catalog.title} - {self.sku}"

    # Gives all the attributes of a product in key value pair.
    def get_attributes(self):
        return {
            av.attribute.name: av.value.value
            for av in self.attribute_values.select_related("attribute", "value")
        }


class ProductAttributeValues(BaseModel):
    """Store attribue value mapping for each product variant."""

    variant = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="attribute_values"
    )
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE)
    value = models.ForeignKey(AttributeValue, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["variant", "attribute"],
                condition=Q(is_deleted=False),
                name="unique_variant_attribute",
            )
        ]

    def __str__(self):
        return f"{self.variant} - {self.attribute.name}: {self.value.value}"


class ProductImage(BaseModel):
    """Store the images related to the product variants."""

    variant = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="product_variant_images/")
    display_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    class Meta:
        ordering = ["display_order"]
