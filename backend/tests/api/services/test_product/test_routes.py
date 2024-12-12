# backend/tests/api/services/test_product/test_routes.py
import unittest
from unittest.mock import patch, MagicMock
from flask import Flask, session, jsonify
from api.services.product.routes import product_bp, product_service


class TestProductRoutes(unittest.TestCase):
    def setUp(self):
        """
        Set up the Flask application and test client.
        """
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.config['SECRET_KEY'] = 'test-secret-key'
        self.app.register_blueprint(product_bp, url_prefix='/product')
        self.client = self.app.test_client()

    @patch('api.services.product.routes.login_required', return_value=lambda x: x)
    @patch('api.services.product.routes.product_service.get_user_products')
    def test_get_user_products_success(self, mock_get_user_products, mock_login_required):
        """
        Test successful retrieval of user products.
        """
        mock_get_user_products.return_value = [
            MagicMock(product_id="product1", product_name="Product 1"),
            MagicMock(product_id="product2", product_name="Product 2")
        ]
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/product/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['products']), 2)

    @patch('api.services.product.routes.product_service.get_user_products', side_effect=Exception("Unexpected error"))
    def test_get_user_products_failure(self, mock_get_user_products):
        """
        Test failure during retrieval of user products.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/product/')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.product.routes.product_service.get_product')
    def test_get_product_success(self, mock_get_product):
        """
        Test successful retrieval of a product by ID.
        """
        mock_product = MagicMock(product_id="product1", product_name="Product 1")
        mock_get_product.return_value = mock_product

        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/product/product1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['product_name'], "Product 1")

    @patch('api.services.product.routes.product_service.get_product', side_effect=Exception("Product not found"))
    def test_get_product_failure(self, mock_get_product):
        """
        Test failure during retrieval of a product by ID.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/product/product1')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.product.routes.product_service.update_product')
    def test_update_product_success(self, mock_update_product):
        """
        Test successful update of a product.
        """
        mock_update_product.return_value = MagicMock(product_id="product1", product_name="Updated Product")

        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/product/product1', json={"product_name": "Updated Product"})
        self.assertEqual(response.status_code, 302)

    @patch('api.services.product.routes.product_service.update_product', side_effect=Exception("Update failed"))
    def test_update_product_failure(self, mock_update_product):
        """
        Test failure during update of a product.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/product/product1', json={"product_name": "Updated Product"})
        self.assertEqual(response.status_code, 500)

    @patch('api.services.product.routes.product_service.delete_product')
    def test_delete_product_success(self, mock_delete_product):
        """
        Test successful deletion of a product.
        """
        mock_delete_product.return_value = True

        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.delete('/product/product1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Product deleted successfully')

    @patch('api.services.product.routes.product_service.delete_product', side_effect=Exception("Delete failed"))
    def test_delete_product_failure(self, mock_delete_product):
        """
        Test failure during deletion of a product.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.delete('/product/product1')
        self.assertEqual(response.status_code, 500)

    @patch('api.services.product.routes.product_service.create_product')
    def test_create_product_success(self, mock_create_product):
        """
        Test successful creation of a product.
        """
        mock_create_product.return_value = MagicMock(product_id="product1", product_name="New Product")

        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/product/create', data={"product_name": "New Product"})
        self.assertEqual(response.status_code, 302)

    @patch('api.services.product.routes.product_service.create_product', side_effect=Exception("Creation failed"))
    def test_create_product_failure(self, mock_create_product):
        """
        Test failure during creation of a product.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/product/create', data={"product_name": "New Product"})
        self.assertEqual(response.status_code, 302)

    @patch('api.services.product.routes.product_service.get_user_products')
    def test_portal_success(self, mock_get_user_products):
        """
        Test successful rendering of the product management portal.
        """
        mock_get_user_products.return_value = [
            MagicMock(product_id="product1", product_name="Product 1"),
            MagicMock(product_id="product2", product_name="Product 2")
        ]

        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/product/portal')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Product 1', response.data)
        self.assertIn(b'Product 2', response.data)


if __name__ == "__main__":
    unittest.main()
