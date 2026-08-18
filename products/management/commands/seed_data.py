from django.core.management.base import BaseCommand
from faker import Faker

from products.models import Category, Product
from stores.models import Store, Inventory


class Command(BaseCommand):
    help = "Generate dummy data for the Aforro assignment"

    def handle(self, *args, **options):

        fake = Faker()

        # ==========================================
        # 1. CREATE / VERIFY CATEGORIES
        # ==========================================

        category_names = [
            "Electronics",
            "Laptops",
            "Mobile Phones",
            "Accessories",
            "Home Appliances",
            "Furniture",
            "Books",
            "Clothing",
            "Sports",
            "Groceries",
            "Beauty",
            "Toys",
        ]

        categories = [
            Category(name=name)
            for name in category_names
        ]

        Category.objects.bulk_create(
            categories,
            ignore_conflicts=True
        )

        categories = list(Category.objects.all())

        self.stdout.write(
            self.style.SUCCESS(
                f"Categories available: {len(categories)}"
            )
        )

        # ==========================================
        # 2. CREATE PRODUCTS IF NEEDED
        # ==========================================

        existing_product_count = Product.objects.count()

        if existing_product_count < 1000:

            products_to_create = 1000 - existing_product_count

            products = []

            for _ in range(products_to_create):
                products.append(
                    Product(
                        title=fake.unique.catch_phrase(),
                        description=fake.text(max_nb_chars=200),
                        price=fake.pydecimal(
                            left_digits=4,
                            right_digits=2,
                            positive=True
                        ),
                        category=fake.random_element(categories),
                    )
                )

            Product.objects.bulk_create(products)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Created {len(products)} products."
                )
            )

        else:
            self.stdout.write(
                self.style.WARNING(
                    f"Products already available: "
                    f"{existing_product_count}. Skipping creation."
                )
            )

        # ==========================================
        # 3. CREATE STORES IF NEEDED
        # ==========================================

        existing_store_count = Store.objects.count()

        if existing_store_count < 20:

            stores_to_create = 20 - existing_store_count

            stores = []

            for i in range(stores_to_create):
                store_number = existing_store_count + i + 1

                stores.append(
                    Store(
                        name=f"Store {store_number}",
                        location=fake.city()
                    )
                )

            Store.objects.bulk_create(stores)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Created {len(stores)} stores."
                )
            )

        else:
            self.stdout.write(
                self.style.WARNING(
                    f"Stores already available: "
                    f"{existing_store_count}. Skipping creation."
                )
            )

        # ==========================================
        # 4. CREATE INVENTORY
        # ==========================================

        products = list(
            Product.objects.all().order_by("id")
        )

        stores = list(
            Store.objects.all().order_by("id")
        )

        # Requirement:
        # Every store must have at least 300 products.

        products_for_inventory = products[:300]

        inventory_rows = []

        for store in stores:

            # Find products this store already has.
            existing_product_ids = set(
                Inventory.objects.filter(
                    store=store
                ).values_list(
                    "product_id",
                    flat=True
                )
            )

            for product in products_for_inventory:

                if product.id in existing_product_ids:
                    continue

                inventory_rows.append(
                    Inventory(
                        store=store,
                        product=product,
                        quantity=fake.random_int(
                            min=0,
                            max=100
                        )
                    )
                )

        Inventory.objects.bulk_create(
            inventory_rows,
            ignore_conflicts=True
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {len(inventory_rows)} inventory rows."
            )
        )

        # ==========================================
        # 5. FINAL SUMMARY
        # ==========================================

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS("Seed data completed!")
        )

        self.stdout.write(
            f"Categories: {Category.objects.count()}"
        )

        self.stdout.write(
            f"Products: {Product.objects.count()}"
        )

        self.stdout.write(
            f"Stores: {Store.objects.count()}"
        )

        self.stdout.write(
            f"Inventory: {Inventory.objects.count()}"
        )