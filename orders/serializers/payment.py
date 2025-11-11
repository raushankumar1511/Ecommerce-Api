from rest_framework import serializers

from orders.models import Order


class PaymentVerifySerializer(serializers.Serializer):
    razorpay_payment_link_id = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_payment_link_reference_id = serializers.CharField()
    razorpay_payment_link_status = serializers.CharField()
    razorpay_signature = serializers.CharField()

class PaymentRetrySerializer(serializers.Serializer):
    order_id = serializers.UUIDField()
    
    # def validate_order_id(self, order_id):
    #     try:
    #         order = Order.objects.get(id=order_id, user=self.context.get("request").user)
    #     except Order.DoesNotExist:
            

