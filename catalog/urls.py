from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views.category import CategoryViewSet

category_router = DefaultRouter()
category_router.register("categories", CategoryViewSet, basename="categories")

urlpatterns = [
    path("", include(category_router.urls)),
]
