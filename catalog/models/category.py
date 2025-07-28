from django.db import models

from utils.base_model import BaseModel


class Category(BaseModel):
    """Cateogory model to store category details."""

    name = models.CharField(max_length=120)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=120, unique=True)
    parent = models.ForeignKey(
        "self", blank=True, null=True, on_delete=models.CASCADE, related_name="children"
    )
    image = models.ImageField(upload_to="category_images/", blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"
        verbose_name = "Category"
