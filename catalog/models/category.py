from django.db import models
from django.db.models.query import Q

from utils.base_model import BaseModel


class Category(BaseModel):
    """Category model to store category details."""

    name = models.CharField(max_length=120)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=120)
    parent = models.ForeignKey(
        "self", blank=True, null=True, on_delete=models.CASCADE, related_name="children"
    )
    image = models.ImageField(upload_to="category_images/", blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["slug"],
                condition=Q(is_deleted=False),
                name="unique_category_slug",
            )
        ]

    def has_children(self):
        return self.children.filter(is_deleted=False).exists()


class Attribute(BaseModel):
    """stores various product attributes(eg: size, color, ram, storage, etc...)"""

    name = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                condition=Q(is_deleted=False),
                name="unique_attribute_name",
            )
        ]

    def __str__(self):
        return self.name


class AttributeValue(BaseModel):
    """Stores possible values for an attribute within a specific category."""

    attribute = models.ForeignKey(
        Attribute, on_delete=models.CASCADE, related_name="values"
    )
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="attribute_values"
    )
    value = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attribute", "category", "value"],
                condition=Q(is_deleted=False),
                name="unique_category_attribute_value",
            )
        ]

    def __str__(self):
        return f"{self.category.name} > {self.attribute.name}: {self.value}"


class CategoryAttribute(BaseModel):
    """Links attributes to a category."""

    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="attributes"
    )
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE)
    required = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["category", "attribute"],
                condition=Q(is_deleted=False),
                name="unique_category_attribute",
            )
        ]
