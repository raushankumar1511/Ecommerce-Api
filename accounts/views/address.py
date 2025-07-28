import logging

from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from ..models.address import Address
from ..serializers.address import AddressSerializer

logger = logging.getLogger("django")


class AddressViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user addresses.
    - Supports listing, creating, updating, deleting, and setting a default address.
    """

    serializer_class = AddressSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["pincode", "city", "state", "address_type", "is_default"]
    ordering_fields = ["created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user, is_deleted=False)

    def destroy(self, request, *args, **kwargs):
        address = self.get_object()
        was_default = address.is_default

        with transaction.atomic():
            address.is_deleted = True
            address.save()
            logger.info(
                f"Soft-deleted address ID {address.id} for user {request.user.id}"
            )

            # If the deleted address was default, set the most recent remaining address as default.
            if was_default:
                new_default_address = (
                    Address.objects.filter(user=request.user, is_deleted=False)
                    .exclude(id=address.id)
                    .order_by("-created_at")
                    .first()
                )
                if new_default_address:
                    new_default_address.is_default = True
                    new_default_address.save()
                    logger.info(
                        f"Default address set to ID {new_default_address.id} for user {request.user.id}"
                    )

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def set_default(self, request, pk=None):
        """
        Sets the specified address as the default address for the user.
        """
        address = self.get_object()

        with transaction.atomic():
            Address.objects.filter(user=request.user, is_default=True).exclude(
                id=address.id
            ).update(is_default=False)
            address.is_default = True
            address.save()

        logger.info(
            f"Address ID {address.id} set as default for user {request.user.id}"
        )
        return Response(
            {
                "message": "Address set as default successfully",
            },
            status=status.HTTP_200_OK,
        )
