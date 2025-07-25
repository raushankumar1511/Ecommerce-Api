from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer, ValidationError

from .models import Category


class CategoryBaseSerializer(ModelSerializer):
    """Base serializer for the category object."""

    has_subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "parent",
            "image",
            "has_subcategories",
        ]
        read_only_fields = ["id", "slug"]

    def validate_name(self, value):
        """Validates the category name and check that its slug is unique or not"""

        slug_value = slugify(value)
        # Ensure that provided is name is valid or not.
        if not slug_value:
            raise ValidationError("Enter a valid category name.")

        queryset = Category.objects.filter(slug=slug_value, is_deleted=False)

        # If these is update call then exclude the category itself while checking the name uniqueness.
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.exists():
            raise ValidationError("Category with this name already exists.")

        return value

    def validate(self, attrs):
        # Ensure slug is correctly set for create and update.
        name = attrs.get("name")
        if name:
            slug_value = slugify(name)
            attrs["slug"] = slug_value
        return attrs

    def get_has_subcategories(self, category):
        """Check if category have active subcategories or not."""

        if category.children.filter(is_deleted=False).exists():
            return True
        return False


class CategorySerializer(CategoryBaseSerializer):
    class Meta(CategoryBaseSerializer.Meta):
        pass


class CategoryUpdateSerializer(CategoryBaseSerializer):
    class Meta(CategoryBaseSerializer.Meta):
        read_only_fields = CategoryBaseSerializer.Meta.read_only_fields + ["parent"]


class CategoryChildSerializer(CategoryBaseSerializer):
    class Meta(CategoryBaseSerializer.Meta):
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "image",
            "has_subcategories",
        ]
