from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views.cart import CartItemViewSet, CartView
from .views.wishlist import WishListItemAddView, WishListItemRemoveView, WishListView

router = DefaultRouter()
router.register("cart/items", CartItemViewSet, basename="cartitems")

urlpatterns = [
    path("wishlist/", WishListView.as_view(), name="wishlist"),
    path("wishlist/add/", WishListItemAddView.as_view(), name="wishlist_add_item"),
    path(
        "wishlist/remove/",
        WishListItemRemoveView.as_view(),
        name="wishlist_remove_item",
    ),
    # cart paths
    path("cart/", CartView.as_view()),
    path("", include(router.urls)),
]
