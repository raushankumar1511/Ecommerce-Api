from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AddressViewSet


address_router = DefaultRouter()
address_router.register("addresses", AddressViewSet, basename="addresses")

urlpatterns = [
    path("", include(address_router.urls)),
]
