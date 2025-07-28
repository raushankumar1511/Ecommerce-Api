import logging

from django.db import DatabaseError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from ..models.category import Category
from ..serializers.category import (
    CategoryChildSerializer,
    CategorySerializer,
    CategoryUpdateSerializer,
)

logger = logging.getLogger("django")


class CategoryViewSet(viewsets.ModelViewSet):
    """
    Viewset for performing CRUD operations of on categories.
    - Provides actions for listing, retrieving, creating, updating, deleting,
    and fetching subcategories of categories.
    """

    def get_serializer_class(self):
        """Return appropiate serilizer class based on action"""

        if self.action in ["update", "partial_update"]:
            return CategoryUpdateSerializer
        elif self.action == "get_sub_categories":
            return CategoryChildSerializer
        return CategorySerializer

    def get_permissions(self):
        """Returns the appropriate permissions based on the action."""

        if self.action in ["list", "retrieve", "get_sub_categories"]:
            return [AllowAny()]
        elif self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return super().get_permissions()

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
