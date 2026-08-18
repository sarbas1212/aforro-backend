from orders.tasks import send_order_confirmation

from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order, OrderItem
from orders.serializers import OrderCreateSerializer
from stores.models import Store, Inventory


class OrderCreateView(APIView):

    @transaction.atomic
    def post(self, request):

        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        store_id = serializer.validated_data["store_id"]
        items = serializer.validated_data["items"]

        try:
            store = Store.objects.get(id=store_id)
        except Store.DoesNotExist:
            return Response(
                {"detail": "Store not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        product_ids = [
            item["product_id"]
            for item in items
        ]

        # Lock inventory rows until this transaction completes.
        inventory_rows = (
            Inventory.objects
            .select_for_update()
            .select_related("product")
            .filter(
                store=store,
                product_id__in=product_ids
            )
        )

        inventory_map = {
            inventory.product_id: inventory
            for inventory in inventory_rows
        }

        insufficient_products = []

        for item in items:
            product_id = item["product_id"]
            requested_quantity = item["quantity_requested"]

            inventory = inventory_map.get(product_id)

            if (
                inventory is None
                or inventory.quantity < requested_quantity
            ):
                insufficient_products.append({
                    "product_id": product_id,
                    "requested": requested_quantity,
                    "available": (
                        inventory.quantity
                        if inventory
                        else 0
                    )
                })

        # Create rejected order if any item has insufficient stock.
        if insufficient_products:

            order = Order.objects.create(
                store=store,
                status=Order.Status.REJECTED
            )

            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    product_id=item["product_id"],
                    quantity_requested=item["quantity_requested"]
                )
                for item in items
            ])

            return Response(
                {
                    "id": order.id,
                    "status": order.status,
                    "created_at": order.created_at,
                    "items": items,
                    "insufficient_products": insufficient_products,
                },
                status=status.HTTP_201_CREATED
            )

        # All products have enough stock.
        for item in items:
            inventory = inventory_map[item["product_id"]]

            inventory.quantity -= item["quantity_requested"]

        Inventory.objects.bulk_update(
            inventory_map.values(),
            ["quantity"]
        )

        order = Order.objects.create(
            store=store,
            status=Order.Status.CONFIRMED
        )

        OrderItem.objects.bulk_create([
            OrderItem(
                order=order,
                product_id=item["product_id"],
                quantity_requested=item["quantity_requested"]
            )
            for item in items
        ])

        transaction.on_commit(
            lambda: send_order_confirmation.delay(order.id)
        )

        return Response(
            {
                "id": order.id,
                "status": order.status,
                "created_at": order.created_at,
                "items": items,
            },
            status=status.HTTP_201_CREATED
        )