import logging

from rest_framework import permissions, status, views
from rest_framework.response import Response

from shopping.serializers.wishlist import WishListItemSerializer, WishListSerializer

from ..models.wishlist import WishList

logger = logging.getLogger("django")


class WishListView(views.APIView):
    """Api view to retrieve the authenticated user wishlist."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        wishlist, _ = WishList.objects.prefetch_related(
            "product_catalogues__brand", "product_catalogues__category"
        ).get_or_create(user=request.user)
        serializer = WishListSerializer(wishlist)
        logger.info(f"Wishlist retrieved for user {request.user.id}")
        return Response(serializer.data, status=status.HTTP_200_OK)


class WishListItemAddView(views.APIView):
    """Api view to add to product to the authenticated user wishlist."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        wishlist, _ = WishList.objects.get_or_create(user=request.user)
        serializer = WishListItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product_catalogue = serializer.validated_data["product_catalogue"]
        wishlist.add_item(product_catalogue)

        logger.info(
            f"Product_catalogue {product_catalogue.id} added to user {request.user.id} wishlist."
        )
        return Response(
            {"message": "Product Catalogue successfully added to wishlist."},
            status=status.HTTP_200_OK,
        )


class WishListItemRemoveView(views.APIView):
    """Api view to remove a product from the authenticated user wishlist."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        wishlist, _ = WishList.objects.get_or_create(user=request.user)
        serializer = WishListItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product_catalogue = serializer.validated_data["product_catalogue"]
        wishlist.remove_item(product_catalogue)

        logger.info(
            f"Product_catalogue {product_catalogue.id} removed from user {request.user.id} wishlist."
        )
        return Response(
            {"message": "Product Catalogue successfully removed from wishlist."},
            status=status.HTTP_200_OK,
        )
