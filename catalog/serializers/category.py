from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.serializers import ValidationError

from utils.base_serializer import DynamicFieldModelSerializer

from ..models.category import Category


class CategoryBaseSerializer(DynamicFieldModelSerializer):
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

    def validate_parent(self, parent):
        if parent.is_deleted:
            raise serializers.ValidationError("Parent category not found.")

        if parent.product_catalogues.exists():
            raise serializers.ValidationError(
                "Cannot assign this category as parent, as it already have products."
            )
        return parent

    def get_has_subcategories(self, category):
        """Check if category have active subcategories or not."""

        if category.children.filter(is_deleted=False).exists():
            return True
        return False


class CategorySerializer(CategoryBaseSerializer):
    class Meta(CategoryBaseSerializer.Meta):
        pass

    def create(self, validated_data):
        validated_data["slug"] = slugify(validated_data["name"])
        return super().create(validated_data)


class CategoryUpdateSerializer(CategoryBaseSerializer):
    class Meta(CategoryBaseSerializer.Meta):
        read_only_fields = CategoryBaseSerializer.Meta.read_only_fields + ["parent"]

    def update(self, instance, validated_data):
        category_name = validated_data.get("name")
        if category_name:
            slug_value = slugify(category_name)
            validated_data["slug"] = slug_value

        return super().update(instance, validated_data)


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


class CategoryTreeSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "children"]

    def get_children(self, obj):
        children_qs = obj.children.filter(is_deleted=False)
        return CategoryTreeSerializer(children_qs, many=True).data
