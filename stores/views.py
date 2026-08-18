from django.db.models import Sum
from rest_framework import generics

from orders.models import Order
from stores.models import Store, Inventory
from stores.serializers import (
    OrderListSerializer,
    InventoryListSerializer,
)


class StoreOrderListView(generics.ListAPIView):
    serializer_class = OrderListSerializer

    def get_queryset(self):
        store_id = self.kwargs["store_id"]

        return (
            Order.objects
            .filter(store_id=store_id)
            .annotate(
                total_items=Sum("items__quantity_requested")
            )
            .order_by("-created_at")
        )


class StoreInventoryListView(generics.ListAPIView):
    serializer_class = InventoryListSerializer

    def get_queryset(self):
        store_id = self.kwargs["store_id"]

        return (
            Inventory.objects
            .filter(store_id=store_id)
            .select_related(
                "product",
                "product__category"
            )
            .order_by("product__title")
        )