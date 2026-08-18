from rest_framework import serializers
from products.models import Product

class ProductSearchSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    description = serializers.CharField(allow_null=True)
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    category = serializers.CharField(
        source="category.name"
    )
    inventory_quantity = serializers.IntegerField(
        allow_null=True,
        required=False
    )


class ProdcutSuggestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["title"]