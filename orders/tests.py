from django.test import TestCase
from rest_framework.test import APIClient

from products.models import Category, Product
from stores.models import Store, Inventory
from orders.models import Order

class OrderAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.product = Product.objects.create(
            title="Laptop",
            description="Test laptop",
            price=50000,
            category=self.category,
        )

        self.product2 = Product.objects.create(
            title="Mouse",
            description="Wireless mouse",
            price=1000,
            category=self.category,
        )

        self.store = Store.objects.create(
            name="Test Store",
            location="Kochi",
        )

        self.inventory = Inventory.objects.create(
            store=self.store,
            product=self.product,
            quantity=10,
        )

        self.inventory2 = Inventory.objects.create(
            store=self.store,
            product=self.product2,
            quantity=5,
        )

    def test_successful_order_deducts_stock(self):
        response = self.client.post(
            "/orders/",
            {
                "store_id": self.store.id,
                "items": [
                    {
                        "product_id": self.product.id,
                        "quantity_requested": 3,
                    }
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity, 7)
        self.assertEqual(response.data["status"], "CONFIRMED")

    def test_insufficient_stock_rejects_order(self):
        response = self.client.post(
            "/orders/",
            {
                "store_id": self.store.id,
                "items": [
                    {
                        "product_id": self.product.id,
                        "quantity_requested": 20,
                    }
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity, 10)
        self.assertEqual(response.data["status"], "REJECTED")

    def test_order_listing(self):
        response = self.client.post(
            "/orders/",
            {
                "store_id": self.store.id,
                "items": [
                    {
                        "product_id": self.product.id,
                        "quantity_requested": 2,
                    }
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        response = self.client.get(
            f"/stores/{self.store.id}/orders/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_inventory_listing(self):
        response = self.client.get(
            f"/stores/{self.store.id}/inventory/"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 2)

        titles = [
            item["product_title"]
            for item in response.data
        ]

        # Inventory must be alphabetically sorted
        self.assertEqual(
            titles,
            sorted(titles),
        )

    def test_product_search(self):
        response = self.client.get(
            "/api/search/products/?q=laptop"
        )

        self.assertEqual(response.status_code, 200)

        # At least one matching product should be returned
        self.assertTrue(
            len(response.data["results"]) >= 1
        )