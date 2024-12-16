# backend/tests/api/services/test_product/test_schemas.py
import unittest
from marshmallow.exceptions import ValidationError
from api.services.product.schemas import ProductSchema, ProductUpdateSchema
from datetime import datetime, timezone

class TestProductSchema(unittest.TestCase):
    def setUp(self):
        """
        Set up schema instances for testing.
        """
        self.schema = ProductSchema()

    def test_valid_product_serialization(self):
        """
        Test that valid product data is serialized correctly.
        """
        valid_data = {
            "product_id": "12345",
            "product_name": "Test Product",
            "product_url": "https://example.com",
            "category": "Software",
            "description": "This is a test product.",
            "created_at": datetime(2024, 1, 1, tzinfo=timezone.utc)
        }
        serialized_data = self.schema.dump(valid_data)
        self.assertEqual(serialized_data["product_id"], "12345")
        self.assertEqual(serialized_data["product_name"], "Test Product")
        self.assertEqual(serialized_data["product_url"], "https://example.com")
        self.assertEqual(serialized_data["category"], "Software")
        self.assertEqual(serialized_data["description"], "This is a test product.")
        self.assertEqual(serialized_data["created_at"], "2024-01-01T00:00:00+00:00")

    def test_valid_product_deserialization(self):
        """
        Test that valid product data is deserialized correctly.
        """
        valid_data = {
            "product_name": "Test Product",
            "product_url": "https://example.com",
            "category": "Software",
            "description": "This is a test product."
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertEqual(deserialized_data["product_name"], "Test Product")
        self.assertEqual(deserialized_data["product_url"], "https://example.com")
        self.assertEqual(deserialized_data["category"], "Software")
        self.assertEqual(deserialized_data["description"], "This is a test product.")

    def test_missing_required_field(self):
        """
        Test that missing the required 'product_name' field raises a ValidationError.
        """
        invalid_data = {
            "product_url": "https://example.com",
            "category": "Software"
        }
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("product_name", context.exception.messages)

    def test_invalid_product_url(self):
        """
        Test that an invalid URL raises a ValidationError.
        """
        invalid_data = {
            "product_name": "Test Product",
            "product_url": "invalid-url",
            "category": "Software"
        }
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("product_url", context.exception.messages)

    def test_optional_fields(self):
        """
        Test that optional fields can be omitted.
        """
        valid_data = {
            "product_name": "Test Product"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertEqual(deserialized_data["product_name"], "Test Product")
        self.assertNotIn("product_url", deserialized_data)
        self.assertNotIn("category", deserialized_data)
        self.assertNotIn("description", deserialized_data)

    def test_category_length_validation(self):
        """
        Test that a category exceeding max length raises a ValidationError.
        """
        invalid_data = {
            "product_name": "Test Product",
            "category": "a" * 256
        }
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("category", context.exception.messages)


class TestProductUpdateSchema(unittest.TestCase):
    def setUp(self):
        """
        Set up schema instances for testing.
        """
        self.schema = ProductUpdateSchema()

    def test_valid_product_update_serialization(self):
        """
        Test that valid product update data is serialized correctly.
        """
        valid_data = {
            "product_name": "Updated Product",
            "product_url": "https://example.com",
            "category": "Updated Software",
            "description": "This is an updated product."
        }
        serialized_data = self.schema.dump(valid_data)
        self.assertEqual(serialized_data["product_name"], "Updated Product")
        self.assertEqual(serialized_data["product_url"], "https://example.com")
        self.assertEqual(serialized_data["category"], "Updated Software")
        self.assertEqual(serialized_data["description"], "This is an updated product.")

    def test_valid_product_update_partial(self):
        """
        Test that partial updates are allowed.
        """
        valid_data = {
            "product_name": "Updated Product"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertEqual(deserialized_data["product_name"], "Updated Product")
        self.assertNotIn("product_url", deserialized_data)
        self.assertNotIn("category", deserialized_data)
        self.assertNotIn("description", deserialized_data)

    def test_invalid_product_update_url(self):
        """
        Test that an invalid URL in updates raises a ValidationError.
        """
        invalid_data = {
            "product_url": "invalid-url"
        }
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("product_url", context.exception.messages)

    def test_product_update_extra_fields(self):
        """
        Test that extra fields are ignored during deserialization.
        """
        valid_data = {
            "product_name": "Updated Product",
            "extra_field": "Should be ignored"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertEqual(deserialized_data["product_name"], "Updated Product")
        self.assertNotIn("extra_field", deserialized_data)


if __name__ == "__main__":
    unittest.main()
