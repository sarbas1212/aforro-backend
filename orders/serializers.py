from rest_framework import serializers

from products.models import Product
from orders.models import Order, OrderItem


class OrderItemInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity_requested = serializers.IntegerField(min_value=1)


class OrderCreateSerializer(serializers.Serializer):
    store_id = serializers.IntegerField()
    items = OrderItemInputSerializer(many=True)

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError(
                "At least one product is required."
            )

        product_ids = [item["product_id"] for item in value]

        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError(
                "Duplicate products are not allowed."
            )

        existing_product_ids = set(
            Product.objects.filter(
                id__in=product_ids
            ).values_list("id", flat=True)
        )

        missing_products = set(product_ids) - existing_product_ids

        if missing_products:
            raise serializers.ValidationError(
                f"Products not found: {sorted(missing_products)}"
            )

        return value