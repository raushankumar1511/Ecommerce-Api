from rest_framework import serializers

from utils.base_serializer import DynamicFieldModelSerializer
from utils.validators import normalize_string

from ..models.category import Attribute, AttributeValue, CategoryAttribute


class AttributeSerializer(DynamicFieldModelSerializer):
    """Serializer to validate the Attribute model.s"""

    class Meta:
        model = Attribute
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_name(self, name):
        name = normalize_string(name)
        if not name:
            raise serializers.ValidationError("Enter the valid attribute name.")

        queryset = Attribute.objects.filter(name=name, is_deleted=False)
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.exists():
            raise serializers.ValidationError(
                "Attribute with this name already exists."
            )
        return name


class AttributeValueSerializer(DynamicFieldModelSerializer):
    """Seraializer to validate AttributeValue model."""

    class Meta:
        model = AttributeValue
        fields = ["id", "category", "value", "created_at"]
        read_only_fields = ["id", "created_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")

        # In update request category cannot be updated.
        if request and request.method in ["PUT", "PATCH"]:
            self.fields["category"].read_only = True

    def validate_value(self, value):
        value = normalize_string(value)
        if not value:
            raise serializers.ValidationError("Provide a valid attribute value")
        return value

    def validate_category(self, category):
        if category.is_deleted:
            raise serializers.ValidationError("Category not found.")
        return category

    def validate(self, attrs):
        attribute = self.context.get("attribute")
        category = self.instance.category if self.instance else attrs.get("category")
        value = attrs.get("value")

        # Check if CategoryAttribute exists
        if not CategoryAttribute.objects.filter(
            attribute=attribute,
            category=category,
            is_deleted=False,
        ).exists():
            raise serializers.ValidationError(
                f"Attribute {attribute.name} is not linked to category '{category.name} so cannot create value for it in this category."
            )

        # Check for duplicates
        queryset = AttributeValue.objects.filter(
            attribute=attribute,
            category=category,
            value=value,
            is_deleted=False,
        )
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.exists():
            raise serializers.ValidationError(
                {
                    "value": f"Value {value} already exists for attribute {attribute.name} in category {category.name}."
                }
            )

        return attrs


class CategoryAttributeSerializer(serializers.ModelSerializer):
    """Serializer for validating and creating category-attribute relationships."""

    class Meta:
        model = CategoryAttribute
        fields = ["id", "category", "attribute", "required", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_category(self, category):
        if category.is_deleted:
            raise serializers.ValidationError("Category not found.")

        # Only leaf categories can have attributes.
        if category.has_children():
            raise serializers.ValidationError(
                "This category is not a leaf category so it cannot have attributes."
            )
        return category

    def validate_attribute(self, attribute):
        if attribute.is_deleted:
            raise serializers.ValidationError("Attribute not found.")
        return attribute

    def validate(self, data):
        category = data.get("category")
        attribute = data.get("attribute")

        if CategoryAttribute.objects.filter(
            category=category, attribute=attribute, is_deleted=False
        ).exists():
            raise serializers.ValidationError(
                "This attribute is already linked to this category."
            )

        return data
