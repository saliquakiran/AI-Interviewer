# backend/tests/api/models/test_products/test_product.py
import unittest
from api.models.products.product import Product
from api.models.users.user import User
from api.extensions import db
from datetime import datetime, timezone, timedelta
import uuid


class TestProductModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        # Create a test user
        self.user = User(
            user_id=str(uuid.uuid4()),
            username="testuser",
            email="testuser@example.com"
        )
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_product(self):
        """
        Test creating a new product instance and saving it to the database.
        """
        product = Product(
            product_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_name="Test Product",
            product_url="https://example.com/product",
            category="Software",
            description="This is a test product."
        )
        db.session.add(product)
        db.session.commit()

        saved_product = Product.query.first()

        self.assertIsNotNone(saved_product)
        self.assertEqual(saved_product.creator, self.user.user_id)
        self.assertEqual(saved_product.product_name, "Test Product")
        self.assertEqual(saved_product.product_url, "https://example.com/product")
        self.assertEqual(saved_product.category, "Software")
        self.assertEqual(saved_product.description, "This is a test product.")
        self.assertIsNotNone(saved_product.created_at)

    def test_null_creator(self):
        """
        Test that creating a Product without a creator raises an error.
        """
        with self.assertRaises(Exception):
            product = Product(
                product_id=str(uuid.uuid4()),
                creator=None,
                product_name="Product Without Creator",
                product_url="https://example.com/product",
                category="Software",
                description="This should fail."
            )
            db.session.add(product)
            db.session.commit()

    def test_null_product_name(self):
        """
        Test that creating a Product without a product_name raises an error.
        """
        with self.assertRaises(Exception):
            product = Product(
                product_id=str(uuid.uuid4()),
                creator=self.user.user_id,
                product_name=None,
                product_url="https://example.com/product",
                category="Software",
                description="This should fail."
            )
            db.session.add(product)
            db.session.commit()

    def test_empty_product_name(self):
        """
        Test that creating a Product with an empty product_name raises an error.
        """
        with self.assertRaises(Exception):
            product = Product(
                product_id=str(uuid.uuid4()),
                creator=self.user.user_id,
                product_name="",
                product_url="https://example.com/product",
                category="Software",
                description="This should fail."
            )
            db.session.add(product)
            db.session.commit()

    def test_optional_fields(self):
        """
        Test that optional fields (product_url, category, description) can be null.
        """
        product = Product(
            product_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_name="Test Product Without Optional Fields"
        )
        db.session.add(product)
        db.session.commit()

        saved_product = Product.query.first()

        self.assertIsNotNone(saved_product)
        self.assertIsNone(saved_product.product_url)
        self.assertIsNone(saved_product.category)
        self.assertIsNone(saved_product.description)

    def test_default_created_at(self):
        """
        Test that created_at is set to the current UTC time by default.
        """
        product = Product(
            product_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_name="Test Product With Default Created At"
        )
        db.session.add(product)
        db.session.commit()

        saved_product = Product.query.first()
        self.assertIsNotNone(saved_product.created_at)
        self.assertAlmostEqual(
            saved_product.created_at,
            datetime.now(timezone.utc),
            delta=timedelta(seconds=1)
        )

    def test_relationship_with_user(self):
        """
        Test the relationship between Product and User models.
        """
        product = Product(
            product_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_name="Test Relationship Product"
        )
        db.session.add(product)
        db.session.commit()

        saved_product = Product.query.first()
        self.assertEqual(saved_product.creator, self.user.user_id)

    def test_duplicate_product_ids(self):
        """
        Test that creating multiple Products with the same product_id raises an error.
        """
        product_id = str(uuid.uuid4())
        product1 = Product(
            product_id=product_id,
            creator=self.user.user_id,
            product_name="Product 1"
        )
        product2 = Product(
            product_id=product_id,  # Duplicate ID
            creator=self.user.user_id,
            product_name="Product 2"
        )
        db.session.add(product1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(product2)
            db.session.commit()

    def test_cascade_delete_user(self):
        """
        Test that deleting a User cascades to delete associated Products.
        """
        product = Product(
            product_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_name="Cascade Delete Test Product"
        )
        db.session.add(product)
        db.session.commit()

        db.session.delete(self.user)
        db.session.commit()

        self.assertIsNone(Product.query.first())


if __name__ == "__main__":
    unittest.main()
