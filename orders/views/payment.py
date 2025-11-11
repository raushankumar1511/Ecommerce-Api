from rest_framework import exceptions, permissions, status, views
from rest_framework.request import Request
from rest_framework.response import Response

from ecommerce_api.config import Config
from external_services.razorpay_service import razorpay_service
from utils.choices import OrderStatus, PaymentMethod, PaymentStatus
from utils.logger import logger

from ..models import Order, Payment
from ..serializers.payment import PaymentRetrySerializer, PaymentVerifySerializer


class PaymentCallbackView(views.APIView):
    """
    Frontend callback after payment completion.
    Does NOT update order/payment in DB.
    Only verifies signature and returns current status.
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PaymentVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        is_valid = razorpay_service.verify_callback_signature(
            data["razorpay_payment_link_id"],
            data["razorpay_payment_link_reference_id"],
            data["razorpay_payment_link_status"],
            data["razorpay_payment_id"],
            data["razorpay_signature"],
        )
        if not is_valid:
            return Response(
                {"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            payment = Payment.objects.select_related("order").get(
                razorpay_payment_link_id=data["razorpay_payment_link_id"]
            )
        except Payment.DoesNotExist:
            return Response(
                {"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND
            )

        order = payment.order

        return Response(
            {
                "message": "Payment verified successfully. Check order detail for more.",
                "order_id": order.id,
                "order_status": order.status,
                "payment_status": payment.status,
            },
            status=status.HTTP_200_OK,
        )


class PaymentLinkWebhookView(views.APIView):
    """Razorpay webhook used to update the payment and order status."""

    permission_classes = [permissions.AllowAny]

    def post(self, request: Request):
        webhook_signature = request.headers.get("X-Razorpay-Signature")
        webhook_body = request.body.decode("utf-8")

        is_valid = razorpay_service.verify_webhook_signature(
            webhook_body, webhook_signature, Config.RAZORPAY_WEBHOOK_SECRET
        )
        if not is_valid:
            return Response(
                {"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST
            )

        data = request.data
        event = data.get("event")
        payload = data.get("payload", {})

        payment_link_data = payload.get("payment_link", {}).get("entity", {})
        payment_data = payload.get("payment", {}).get("entity", {})

        payment = (
            Payment.objects.select_related("order")
            .filter(razorpay_payment_link_id=payment_link_data.get("id"))
            .first()
        )

        if not payment:
            return Response(
                {"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND
            )

        order = payment.order

        if event == "payment_link.paid":
            payment.status = PaymentStatus.COMPLETED
            payment.razorpay_payment_id = payment_data.get("id")
            order.status = OrderStatus.CONFIRMED
            payment.save(update_fields=["status", "razorpay_payment_id"])
            order.save(update_fields=["status"])
        else:
            payment.status = PaymentStatus.FAILED
            payment.save(update_fields=["status"])
            if order.status != OrderStatus.FAILED:
                order.status = OrderStatus.FAILED
                order.save(update_fields=["status"])
                order.restore_stock()

        return Response(
            {"message": "Payment status updated successfully."},
            status=status.HTTP_200_OK,
        )


class RetryPaymentView(views.APIView):
    """
    Retry payment for an existing order.
    Creates a new payment link if it was not generated before,
    or returns the existing link if already created.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PaymentRetrySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order_id = serializer.validated_data["order_id"]

        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."}, status=status.HTTP_404_NOT_FOUND
            )

        # Order with only online payment method will be eligible to create a payment links
        if order.payment_method != PaymentMethod.ONLINE:
            return Response(
                {
                    "error": "This order is COD, pay the amount at the time of delivery only."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Also the order with the pending order status as well as pending payment status are eligible for the retry payment.
        if order.status != OrderStatus.PENDING:
            return Response(
                {"error": "Order is not pending, retry not allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if order.payment.status != PaymentStatus.PENDING:
            return Response(
                {"error": "Payment is not pending, retry not allowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = order.payment

        # If payment link already exists, return it
        if payment.razorpay_payment_link_id:
            payment_link = razorpay_service.get_payment_link_by_id(
                payment.razorpay_payment_link_id
            )
            if not payment_link:
                return Response(
                    {
                        "error": "Failed to fetch payment link, try again later.",
                        "order_id": order.id,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                {
                    "message": "Existing payment link.",
                    "order_id": order.id,
                    "payment_link": payment_link,
                },
                status=status.HTTP_200_OK,
            )

        # Otherwise, create a new payment link
        payment_link, payment_link_id = razorpay_service.create_payment_link(order)
        if not payment_link or not payment_link_id:
            return Response(
                {
                    "error": "Failed to create payment link. Please try again later.",
                    "order_id": order.id,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Save the payment link in DB
        payment.razorpay_payment_link_id = payment_link_id
        payment.save(update_fields=["razorpay_payment_link_id"])

        return Response(
            {
                "message": "Payment link created successfully.",
                "order_id": order.id,
                "payment_link": payment_link,
            },
            status=status.HTTP_201_CREATED,
        )
