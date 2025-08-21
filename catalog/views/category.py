import logging

from django.db import DatabaseError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from utils.permissions import IsAdminOrReadOnly

from ..models.category import AttributeValue, Category
from ..serializers.category import (
    CategoryChildSerializer,
    CategorySerializer,
    CategoryTreeSerializer,
    CategoryUpdateSerializer,
)

logger = logging.getLogger("django")


class CategoryViewSet(viewsets.ModelViewSet):
    """
    Viewset for performing CRUD operations of on categories.
    - Provides actions for listing, retrieving, creating, updating, deleting,
    and fetching subcategories of categories.
    """

    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        """Return appropiate serilizer class based on action"""

        if self.action in ["update", "partial_update"]:
            return CategoryUpdateSerializer
        elif self.action == "get_sub_categories":
            return CategoryChildSerializer
        return CategorySerializer

    def get_queryset(self):
        """Returns the appropriate queryset based on the action."""

        if self.action == "list":
            return Category.objects.filter(is_deleted=False, parent=None)
        return Category.objects.filter(is_deleted=False)

    def destroy(self, request, *args, **kwargs) -> Response:
        """Destroy method to mark a category soft deleted."""

        category = self.get_object()

        if category.children.filter(is_deleted=False).exists():
            logger.warning(
                f"Cannot delete category {category.id} as its active subcategory exists."
            )
            return Response(
                {"error": "Cannot delete this category, as its subcategory exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            category.is_deleted = True
            category.save()
            logger.info(f"Successfully soft deleted the category {category.id}.")
        except DatabaseError as e:
            logger.error(f"Database error while deleting the category {category.id}")
            return Response(
                {"error": "Failed to delete category, please try again."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(methods=["get"], detail=True, url_path="sub-categories")
    def get_sub_categories(self, request, pk=None):
        """
        Retrieves the subcategories of a given category.
        """
        category = self.get_object()
        queryset = category.children.filter(is_deleted=False)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="tree")
    def category_tree(self, request):
        """Action to get the whole tree of the categories."""

        root_categories = Category.objects.filter(parent=None, is_deleted=False)

        page = self.paginate_queryset(root_categories)
        if page is not None:
            serializer = CategoryTreeSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = CategoryTreeSerializer(root_categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(methods=["get"], detail=True, url_path="attributes")
    def attributes(self, request, pk=None):
        """
        Get all attributes under a particular category with including their possible values.
        """
        category = self.get_object()

        category_attributes = category.attributes.filter(
            is_deleted=False
        ).select_related("attribute")

        # Get all AttributeValues under this category for those attributes
        attribute_ids = [ca.attribute.id for ca in category_attributes]

        attribute_values_queryset = AttributeValue.objects.filter(
            category=category, attribute_id__in=attribute_ids, is_deleted=False
        )

        # Group values by attribute_id
        values_by_attribute = {}
        for val in attribute_values_queryset:
            values_by_attribute.setdefault(val.attribute_id, []).append(
                {"id": val.id, "value": val.value}
            )

        # Final combined response
        response_data = []
        for ca in category_attributes:
            attr = ca.attribute
            response_data.append(
                {
                    "id": attr.id,
                    "name": attr.name,
                    "required": ca.required,
                    "values": values_by_attribute.get(attr.id, []),
                }
            )

        return Response({"attributes": response_data}, status=status.HTTP_200_OK)
