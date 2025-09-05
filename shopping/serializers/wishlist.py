from rest_framework import serializers

from catalog.models.product import ProductCatalogue
from catalog.serializers.product import ProductCatalogueBasicSerializer

from ..models.wishlist import WishList


class WishListSerializer(serializers.ModelSerializer):
    product_catalogues = ProductCatalogueBasicSerializer(many=True, read_only=True)

    class Meta:
        model = WishList
        fields = ("id", "product_catalogues")
        read_only_fields = ["id"]


class WishListItemSerializer(serializers.Serializer):
    product_catalogue = serializers.PrimaryKeyRelatedField(
        queryset=ProductCatalogue.objects.all()
    )
