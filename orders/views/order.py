from django.db.models import Prefetch
from rest_framework import permissions, viewsets

from orders.serializers.order import OrderDetailSerializer, OrderListSerializer

from ..models import Order, OrderItem


class OrderReadOnlyViewset(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Order.objects.all().order_by("created_at")

    def get_queryset(self):
        return self.queryset.prefetch_related(
            Prefetch("items", queryset=OrderItem.objects.select_related("product"))
        ).filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == "list":
            return OrderListSerializer
        return OrderDetailSerializer
