from django.db.models import Q, OuterRef, Subquery
from rest_framework import generics

from products.models import Product
from stores.models import Inventory

from search.serializers import ProductSearchSerializer
from search.pagination import ProductSearchPagination


class ProductSearchView(generics.ListAPIView):
    serializer_class = ProductSearchSerializer
    pagination_class = ProductSearchPagination

    def get_queryset(self):
        queryset = (
            Product.objects
            .select_related("category")
        )

        params = self.request.query_params

        # --------------------------------
        # Keyword search
        # --------------------------------
        query = params.get("q")

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(category__name__icontains=query)
            )

        # --------------------------------
        # Category filter
        # --------------------------------
        category = params.get("category")

        if category:
            queryset = queryset.filter(
                category_id=category
            )

        # --------------------------------
        # Price filters
        # --------------------------------
        min_price = params.get("min_price")
        max_price = params.get("max_price")

        if min_price:
            queryset = queryset.filter(
                price__gte=min_price
            )

        if max_price:
            queryset = queryset.filter(
                price__lte=max_price
            )

        # --------------------------------
        # Store filter
        # --------------------------------
        store_id = params.get("store_id")

        if store_id:
            queryset = queryset.filter(
                inventory__store_id=store_id
            )

            inventory_subquery = (
                Inventory.objects
                .filter(
                    store_id=store_id,
                    product_id=OuterRef("pk")
                )
                .values("quantity")[:1]
            )

            queryset = queryset.annotate(
                inventory_quantity=Subquery(
                    inventory_subquery
                )
            )

        else:
            queryset = queryset.annotate(
                inventory_quantity=Subquery(
                    Inventory.objects
                    .filter(
                        product_id=OuterRef("pk")
                    )
                    .values("quantity")[:1]
                )
            )

        # --------------------------------
        # In-stock filter
        # --------------------------------
        in_stock = params.get("in_stock")

        if in_stock is not None:

            if in_stock.lower() == "true":
                if store_id:
                    queryset = queryset.filter(
                        inventory__store_id=store_id,
                        inventory__quantity__gt=0
                    )
                else:
                    queryset = queryset.filter(
                        inventory__quantity__gt=0
                    )

            elif in_stock.lower() == "false":
                if store_id:
                    queryset = queryset.filter(
                        Q(
                            inventory__store_id=store_id,
                            inventory__quantity=0
                        )
                        | ~Q(
                            inventory__store_id=store_id
                        )
                    )

        # --------------------------------
        # Sorting
        # --------------------------------
        sort = params.get("sort", "newest")

        if sort == "price":
            queryset = queryset.order_by("price")

        elif sort == "-price":
            queryset = queryset.order_by("-price")

        elif sort == "newest":
            queryset = queryset.order_by("-created_at")

        elif sort == "relevance" and query:
            queryset = queryset.order_by(
                "-created_at"
            )

        else:
            queryset = queryset.order_by("-created_at")

        return queryset.distinct()