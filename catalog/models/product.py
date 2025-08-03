from django.db import models
from django.db.models.query import Q

from utils.base_model import BaseModel

from .category import Attribute, AttributeValue, Category


class Brand(BaseModel):
    """Model to store various brands."""

    name = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["name"], condition=Q(is_deleted=False), name="unique_brand_name"
            )
        ]

    def __str__(self):
        return self.name


class ProductCatalogue(BaseModel):
    """Product catalogue model to store basic information of a product."""

    title = models.CharField(max_length=255)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="product_catalogues"
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="product_catalogues",
    )
    description = models.TextField()
    metadata = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.title}"


class Product(BaseModel):
    """Product model to store the various variants of a product catalogue."""

    product_catalog = models.ForeignKey(
        ProductCatalogue, on_delete=models.CASCADE, related_name="products"
    )
    sku = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(blank=True, null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["sku"], condition=Q(is_deleted=False), name="unique_product_sku"
            )
        ]

    def __str__(self):
        return f"{self.product_catalog.title} - {self.sku}"

    # Gives all the attributes of a product in key value pair.
    def get_attributes(self):
        return {
            av.attribute.name: av.attribute_value.value
            for av in self.attribute_values.select_related(
                "attribute", "attribute_value"
            )
        }


class ProductAttributeValue(BaseModel):
    """Store attribue value mapping for each product variant."""

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="attribute_values"
    )
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE)
    attribute_value = models.ForeignKey(AttributeValue, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["product", "attribute"],
                condition=Q(is_deleted=False),
                name="unique_product_attribute",
            )
        ]

    def __str__(self):
        return f"{self.product} - {self.attribute.name}: {self.attribute_value.value}"


class ProductImage(BaseModel):
    """Store the images related to the products."""

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="product_images/")
    display_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["product", "display_order"],
                condition=Q(is_deleted=False),
                name="unique_product_image_order",
            )
        ]
        ordering = ["display_order"]
