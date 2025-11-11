from rest_framework import permissions, status, views
from rest_framework.response import Response

from external_services.razorpay_service import razorpay_service
from utils.choices import OrderStatus, PaymentMethod, PaymentStatus

from ..mixins import CheckoutMixin
from ..models import Payment
from ..serializers.checkout import CheckOutSerializer


class CheckOutView(views.APIView, CheckoutMixin):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user_cart = self.get_user_cart(user=request.user)
        self.validate_user_cart(cart=user_cart)
        return Response(
            {
                "message": "cart is valid.",
                "total_amount": user_cart.total_price,
                "available_payment_methods": [choice.value for choice in PaymentMethod],
            }
        )


class CheckOutConfirmView(views.APIView, CheckoutMixin):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CheckOutSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        user_cart = self.get_user_cart(user=request.user)
        self.validate_user_cart(cart=user_cart)
        order = self.create_order_from_cart(
            user=request.user,
            shipping_address=serializer.validated_data.get("shipping_address"),
            payment_method=serializer.validated_data.get("payment_method"),
            cart=user_cart,
        )
        payment = Payment.objects.create(
            order=order,
            amount=order.total_amount,
            payment_method=order.payment_method,
            status=PaymentStatus.PENDING,
        )

        if order.payment_method == PaymentMethod.COD:
            order.status = OrderStatus.CONFIRMED
            order.save()
            response_message = "Hooray! your order has been placed visit the orders section to view your order."
            return Response(
                {"message": response_message, "order_id": order.id},
                status=status.HTTP_201_CREATED,
            )
        else:
            # Handle razorpay payment link generation
            razorpay_payment_link, razorpay_payment_link_id = (
                razorpay_service.create_payment_link(order=order)
            )
            if not razorpay_payment_link or not razorpay_payment_link_id:
                return Response(
                    {
                        "error": "Failed to create payment link. Please retry the payment.",
                        "order_id": order.id,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            payment.razorpay_payment_link_id = razorpay_payment_link_id
            payment.save()

            response_message = (
                "Hooray! your order has been created. To confirm this order, please complete the payment "
                "by clicking the payment link below."
            )
            response_data = {
                "message": response_message,
                "order_id": order.id,
                "payment_link": str(razorpay_payment_link),
            }
            return Response(response_data, status=status.HTTP_201_CREATED)
