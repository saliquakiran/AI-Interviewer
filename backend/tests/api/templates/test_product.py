import unittest
from run import app  # Import your Flask app instance
from flask import session

class ProductTemplateTestCase(unittest.TestCase):
    """Tests for the product templates rendering correctly."""

    def setUp(self):
        """Set up the test client and mock data."""
        app.testing = True
        self.client = app.test_client()
        self.product_data = {
            "product_id": "123",
            "product_name": "Mock Product",
            "product_url": "https://example.com",
            "category": "Tech",
            "description": "This is a mock product for testing.",
        }
        self.products = [
            {
                "product_id": "123",
                "product_name": "Mock Product 1",
                "product_url": "https://example1.com",
                "category": "Category 1",
                "description": "Mock description 1.",
            },
            {
                "product_id": "456",
                "product_name": "Mock Product 2",
                "product_url": "https://example2.com",
                "category": "Category 2",
                "description": "Mock description 2.",
            },
        ]

    def test_create_product_template(self):
        """Test the create product route renders create.html template correctly."""
        response = self.client.get("/product/create")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Add New Product", response.data)
        self.assertIn(b"Product Name*", response.data)
        self.assertIn(b"Product URL", response.data)
        self.assertIn(b"Create Product", response.data)
        self.assertIn(b"Cancel", response.data)

    def test_edit_product_template(self):
        """Test the edit product route renders edit.html template correctly."""
        response = self.client.get(f"/product/edit/{self.product_data['product_id']}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Edit Product", response.data)
        self.assertIn(self.product_data["product_name"].encode(), response.data)
        self.assertIn(self.product_data["product_url"].encode(), response.data)
        self.assertIn(self.product_data["category"].encode(), response.data)
        self.assertIn(self.product_data["description"].encode(), response.data)
        self.assertIn(b"Save Changes", response.data)
        self.assertIn(b"Cancel", response.data)

    def test_product_portal_template(self):
        """Test the product portal route renders portal.html template correctly."""
        response = self.client.get("/product/portal")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your Products", response.data)
        self.assertIn(b"Add New Product", response.data)
        for product in self.products:
            self.assertIn(product["product_name"].encode(), response.data)
            self.assertIn(product["category"].encode(), response.data)
            self.assertIn(product["description"].encode(), response.data)
            self.assertIn(b"Manage Interviews", response.data)
            self.assertIn(b"Edit", response.data)
            self.assertIn(b"Delete", response.data)

    def test_no_products(self):
        """Test the product portal when no products are available."""
        response = self.client.get("/product/portal")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your Products", response.data)
        self.assertIn(b"No products available", response.data)

    def test_invalid_product_route(self):
        """Test invalid product route returns 404."""
        response = self.client.get("/product/invalid")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Resource not found", response.data)

if __name__ == "__main__":
    unittest.main()
