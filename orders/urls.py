from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views.checkout import CheckOutConfirmView, CheckOutView
from .views.order import OrderReadOnlyViewset
from .views.payment import PaymentCallbackView, PaymentLinkWebhookView, RetryPaymentView

router = DefaultRouter()
router.register("orders", OrderReadOnlyViewset, basename="orders")


urlpatterns = [
    path("checkout/", CheckOutView.as_view()),
    path("checkout/confirm/", CheckOutConfirmView.as_view()),
    path("payments/callback/", PaymentCallbackView.as_view()),
    path("payments/webhook/", PaymentLinkWebhookView.as_view()),
    path("payments/retry/", RetryPaymentView.as_view()),
    path("", include(router.urls)),
]
