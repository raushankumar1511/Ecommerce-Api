from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views.attribute import (
    AttributeValueViewSet,
    AttributeViewSet,
    CategoryAttributeViewSet,
)
from .views.category import CategoryViewSet
from .views.product import BrandViewSet, ProductCatalogueViewSet, ProductViewset

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="categories")
router.register("attributes", AttributeViewSet, basename="attributes")
router.register(
    "category-attributes", CategoryAttributeViewSet, basename="category-attributes"
)
router.register("brands", BrandViewSet, basename="brands")
router.register(
    "productcatalogues", ProductCatalogueViewSet, basename="productcatalogues"
)
router.register("products", ProductViewset, basename="products")


attribute_value_list = AttributeValueViewSet.as_view({"get": "list", "post": "create"})
attribute_value_detail = AttributeValueViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("", include(router.urls)),
    path(
        "attributes/<uuid:attribute_pk>/values/",
        attribute_value_list,
        name="attribute_value_list",
    ),
    path(
        "attributes/<uuid:attribute_pk>/values/<uuid:pk>/",
        attribute_value_detail,
        name="attribute_value_detail",
    ),
]
