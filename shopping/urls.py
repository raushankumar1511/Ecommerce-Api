from django.urls import path

from .views.wishlist import WishListItemAddView, WishListItemRemoveView, WishListView

urlpatterns = [
    path("wishlist/", WishListView.as_view(), name="wishlist"),
    path("wishlist/add/", WishListItemAddView.as_view(), name="wishlist_add_item"),
    path(
        "wishlist/remove/",
        WishListItemRemoveView.as_view(),
        name="wishlist_remove_item",
    ),
]
