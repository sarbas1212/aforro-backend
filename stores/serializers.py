from rest_framework import serializers

from stores.models import Inventory
from orders.models import Order


class OrderListSerializer(serializers.ModelSerializer):
    total_items = serializers.IntegerField(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "created_at",
            "total_items",
        ]


class InventoryListSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(
        source="product.title",
        read_only=True
    )
    price = serializers.DecimalField(
        source="product.price",
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    category_name = serializers.CharField(
        source="product.category.name",
        read_only=True
    )

    class Meta:
        model = Inventory
        fields = [
            "product_title",
            "price",
            "category_name",
            "quantity",
        ]