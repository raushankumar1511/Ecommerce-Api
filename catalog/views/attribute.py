from django.db import transaction
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import exceptions, mixins, status, viewsets
from rest_framework.response import Response

from catalog.models.product import ProductAttributeValue
from utils.permissions import IsAdminOrReadOnly

from ..models.category import Attribute, AttributeValue, CategoryAttribute
from ..serializers.attribute import (
    AttributeSerializer,
    AttributeValueSerializer,
    CategoryAttributeSerializer,
)


class AttributeViewSet(viewsets.ModelViewSet):
    """ViewSet for performing CRUD operation on Attibutes"""

    queryset = Attribute.objects.filter(is_deleted=False)
    serializer_class = AttributeSerializer
    permission_classes = [IsAdminOrReadOnly]

    def destroy(self, request, *args, **kwargs):
        attribute = self.get_object()

        # If this attribute value used in CategoryAttribute or ProductAttributeValue the not delete that.
        if (
            attribute.categoryattribute_set.exists()
            or attribute.productattributevalue_set.exists()
        ):
            raise exceptions.ValidationError(
                "Attribute is in use and cannot be deleted."
            )

        with transaction.atomic():
            attribute.is_deleted = True
            attribute.values.update(is_deleted=True)
            attribute.save()

        return Response(status=status.HTTP_204_NO_CONTENT)


class AttributeValueViewSet(viewsets.ModelViewSet):
    """ViewSet for managing all the CRUD operations of AtrributeValue of a specific attibute."""

    serializer_class = AttributeValueSerializer
    queryset = AttributeValue.objects.all()
    permission_classes = [IsAdminOrReadOnly]

    def get_attribute(self):
        """Give the parent attribute using the attribute_pk from the url parameters."""
        attribute_id = self.kwargs.get("attribute_pk")
        return get_object_or_404(Attribute, pk=attribute_id, is_deleted=False)

    def get_queryset(self):
        """Filter queryset to only include values for the specific attribute"""
        attribute = self.get_attribute()
        return self.queryset.filter(attribute=attribute, is_deleted=False)

    def get_serializer_context(self):
        """Add attribute to serializer context"""
        context = super().get_serializer_context()
        context["attribute"] = self.get_attribute()
        return context

    def perform_create(self, serializer):
        """Set the attribute when creating a new value"""
        attribute = self.get_attribute()
        serializer.save(attribute=attribute)

    def destroy(self, request, *args, **kwargs):
        """Custom destroy logic to check if value is used in products"""
        instance = self.get_object()

        # Check if this value is used in any ProductAttributeValue
        if ProductAttributeValue.objects.filter(attribute_value=instance).exists():
            return Response(
                {
                    "error": "Cannot delete this attribute value as it is used in products."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Soft delete instead of hard delete
        instance.is_deleted = True
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CategoryAttributeViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    ViewSet for managing CategoryAttribute relationships.
    It supports only create, list, retrieve, and delete operations.
    """

    queryset = CategoryAttribute.objects.all()
    serializer_class = CategoryAttributeSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["category"]

    def destroy(self, request, *args, **kwargs):
        """Destroy a model instance."""

        instance = self.get_object()
        with transaction.atomic():
            AttributeValue.objects.filter(
                category=instance.category, attribute=instance.attribute
            ).delete()
            instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
