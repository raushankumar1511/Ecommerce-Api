from rest_framework import viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend

from address.serializers import AddressSerializer
from .models import Address


class AddressViewSet(viewsets.ModelViewSet):
    """View for the Address management"""

    serializer_class = AddressSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["pincode", "city", "state", "address_type", "is_default"]
    ordering_fields = ["created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        user = self.request.user
        return Address.objects.filter(is_deleted=False, user=user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        was_default = instance.is_default
        instance.is_deleted = True
        instance.save()

        # if the address that is being deleted if it is a defalut address the setting the newly created address to default
        if was_default:
            address = (
                Address.objects.filter(user=request.user, is_deleted=False)
                .exclude(id=instance.id)
                .order_by("-created_at")
                .first()
            )
            if address:
                address.is_default = True
                address.save()

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def set_default(self, request, pk=None):
        """Set and address a default"""

        address = self.get_object()
        Address.objects.filter(user=request.user, is_default=True).exclude(
            id=address.id
        ).update(is_default=False)
        address.is_default = True
        address.save()
        return Response(
            {
                "message": "Address set as default successfully",
            },
            status=status.HTTP_200_OK,
        )
