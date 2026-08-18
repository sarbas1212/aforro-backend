from django.core.cache import cache
from django.db.models import Case, IntegerField, Value, When
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status

from products.models import Product


class ProductSuggestView(generics.GenericAPIView):

    def get(self, request):

        query = request.query_params.get("q", "").strip()

        if len(query) < 3:
            return Response(
                {
                    "detail": "Search query must contain at least 3 characters."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cache_key = f"product_suggest:{query.lower()}"

        cached_results = cache.get(cache_key)

        if cached_results is not None:
            return Response({
                "results": cached_results
            })

        products = (
            Product.objects
            .filter(title__icontains=query)
            .annotate(
                match_priority=Case(
                    When(
                        title__istartswith=query,
                        then=Value(0)
                    ),
                    default=Value(1),
                    output_field=IntegerField()
                )
            )
            .order_by(
                "match_priority",
                "title"
            )[:10]
        )

        results = [
            product.title
            for product in products
        ]

        cache.set(
            cache_key,
            results,
            timeout=300
        )

        return Response({
            "results": results
        })