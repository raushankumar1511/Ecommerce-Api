import logging
from datetime import datetime, timedelta

import razorpay

from ecommerce_api.config import Config

logger = logging.getLogger("django")


class RazorpayService:
    def __init__(self):
        self.client = razorpay.Client(
            auth=(Config.RAZORPAY_KEY_ID, Config.RAZORPAY_SECRET)
        )

    def create_payment_link(self, order):
        expiry_timestamp = int(
            (
                datetime.now() + timedelta(minutes=Config.RAZORPAY_LINK_EXPIRY_MINUTES)
            ).timestamp()
        )
        try:
            response = self.client.payment_link.create(
                {
                    "amount": int(order.total_amount * 100),  # in paise
                    "currency": "INR",
                    "reference_id": str(order.id),
                    "accept_partial": False,
                    "reminder_enable": False,
                    "description": f"Order #{order.id}",
                    "customer": {
                        "name": order.user.get_full_name(),
                        "email": order.user.email,
                        "contact": str(order.user.phone_no),
                    },
                    "notify": {"sms": False, "email": False},
                    "callback_url": Config.RAZORPAY_CALLBACK_URL,
                    "callback_method": "get",
                    "expire_by": expiry_timestamp,
                }
            )
        except razorpay.errors.BadRequestError as e:
            logger.error(f"Error occurs while creating the payment link: {str(e)}")
            return None, None
        return response["short_url"], response["id"]

    def verify_callback_signature(
        self,
        payment_link_id,
        payment_link_reference_id,
        payment_link_status,
        razorpay_payment_id,
        razorpay_signature,
    ):
        try:
            payload = {
                "payment_link_id": payment_link_id,
                "payment_link_reference_id": payment_link_reference_id,
                "payment_link_status": payment_link_status,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature,
            }
            self.client.utility.verify_payment_link_signature(payload)
            return True
        except razorpay.errors.SignatureVerificationError:
            return False

    def verify_webhook_signature(self, webhook_body, webhook_signature, webhook_secret):
        try:
            self.client.utility.verify_webhook_signature(
                webhook_body, webhook_signature, webhook_secret
            )
            return True
        except razorpay.errors.SignatureVerificationError:
            return False

    def get_payment_link_by_id(self, payment_link_id: str):
        try:
            response = self.client.payment_link.fetch(payment_link_id)
            return response["short_url"]
        except (razorpay.errors.ServerError, razorpay.errors.BadRequestError):
            return None


razorpay_service = RazorpayService()
