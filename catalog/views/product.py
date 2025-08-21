import logging

from django_filters import rest_framework as filters
from rest_framework import status, viewsets
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from catalog.filters import ProductCatelogueFilter
from utils.permissions import IsAdminOrReadOnly

from ..models.product import Brand, Product, ProductCatalogue
from ..serializers.product import (
    BrandSerializer,
    ProductCatalogueCreateUpdateSerializer,
    ProductCatalogueListSerializer,
    ProductCatalogueRetrieveSerializer,
    ProductCreateUpdateSerializer,
    ProductSerializer,
)

logger = logging.getLogger("django")


class BrandViewSet(viewsets.ModelViewSet):
    """Viewset for performing CRUD on Brand."""

    queryset = Brand.objects.filter(is_deleted=False)
    serializer_class = BrandSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [OrderingFilter]
    ordering_fields = ["name", "created_at"]
    ordering = ["name"]

    def destroy(self, request, *args, **kwargs):
        brand = self.get_object()

        if brand.product_catalogues.filter(is_deleted=False).exists():
            return Response(
                {"error": "Cannot delete this brand it is in use in the products."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        brand.is_deleted = True
        brand.save()
        logger.info(f"Brand {brand.name} marked as deleted.")
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductCatalogueViewSet(viewsets.ModelViewSet):
    """
    Viewset for performing CRUD on ProductCatalogue.
    - Provides Apis for list, retrieve, create, update, and delete of a product_catalogue.
    """

    queryset = ProductCatalogue.objects.all()
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.DjangoFilterBackend, OrderingFilter]
    filterset_class = ProductCatelogueFilter
    ordering_fields = ["created_at"]
    ordering = ["created_at"]

    def get_queryset(self):
        if self.action in ["list", "retrieve"]:
            return self.queryset.select_related("category", "brand").prefetch_related(
                "products__attribute_values__attribute",
                "products__attribute_values__attribute_value",
            )
        return super().get_queryset()

    def get_serializer_class(self):
        if self.action == "list":
            return ProductCatalogueListSerializer
        elif self.action == "retrieve":
            return ProductCatalogueRetrieveSerializer
        # for create, update and partial update
        return ProductCatalogueCreateUpdateSerializer


class ProductViewset(viewsets.ModelViewSet):
    """
    Viewset to perform CRUD on Proudct.
    - Provides endpoints for listing, retrieving, creating(under a particular product_catalogue) \
    udating and deleting product.
    """

    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.DjangoFilterBackend]
    filterset_fields = ["product_catalogue"]

    def get_queryset(self):
        if self.action in ["list", "retrieve"]:
            return Product.objects.select_related(
                "product_catalogue",
                "product_catalogue__category",
                "product_catalogue__brand",
            ).prefetch_related(
                "attribute_values__attribute", "attribute_values__attribute_value"
            )
        return Product.objects.all()

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return ProductSerializer
        return ProductCreateUpdateSerializer