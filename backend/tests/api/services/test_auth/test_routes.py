# backend/tests/api/services/test_auth/test_routes.py
import unittest
from unittest.mock import patch, MagicMock
from flask import Flask, session, jsonify
from api.services.auth.routes import auth_bp, auth_service, User


class TestAuthRoutes(unittest.TestCase):
    def setUp(self):
        """
        Set up the Flask application and test client.
        """
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.config['SECRET_KEY'] = 'test-secret-key'
        self.app.register_blueprint(auth_bp)
        self.client = self.app.test_client()

    def test_home_redirects_to_profile_if_logged_in(self):
        """
        Test that the home route redirects to the profile page if the user is logged in.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = 1  # Simulate logged-in user

        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/auth/profile', response.location)

    def test_home_renders_login_if_not_logged_in(self):
        """
        Test that the home route renders the login page if the user is not logged in.
        """
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Login', response.data)

    @patch('api.services.auth.routes.auth_service.register_new_user')
    def test_register_success(self, mock_register):
        """
        Test successful user registration.
        """
        mock_register.return_value = MagicMock(user_id=1, username="newuser", email="newuser@example.com")

        response = self.client.post('/auth/register', json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['message'], 'Registration successful')
        self.assertEqual(response.json['user']['username'], "newuser")

    @patch('api.services.auth.routes.auth_service.register_new_user', side_effect=Exception("Registration failed"))
    def test_register_failure(self, mock_register):
        """
        Test user registration failure due to an exception.
        """
        response = self.client.post('/auth/register', json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        })

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'An unexpected error occurred')

    @patch('api.services.auth.routes.auth_service.authenticate_user')
    def test_login_success(self, mock_authenticate):
        """
        Test successful login.
        """
        mock_authenticate.return_value = (MagicMock(user_id=1, username="testuser"), True)

        response = self.client.post('/auth/login', json={
            "identifier": "testuser",
            "password": "password123"
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Login successful')

    @patch('api.services.auth.routes.auth_service.authenticate_user', side_effect=Exception("Login failed"))
    def test_login_failure(self, mock_authenticate):
        """
        Test login failure due to an exception.
        """
        response = self.client.post('/auth/login', json={
            "identifier": "testuser",
            "password": "wrongpassword"
        })

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'An unexpected error occurred')

    def test_logout(self):
        """
        Test successful logout.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = 1  # Simulate logged-in user

        response = self.client.get('/auth/logout')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Logout successful')

    @patch('api.services.auth.routes.User.query.get')
    def test_profile_success(self, mock_get_user):
        """
        Test successful retrieval of user profile.
        """
        mock_user = MagicMock(username="testuser", email="testuser@example.com", is_verified=True,
                              created_at="2024-01-01T00:00:00Z", last_login="2024-01-02T00:00:00Z")
        mock_get_user.return_value = mock_user

        with self.client.session_transaction() as session:
            session['user_id'] = 1  # Simulate logged-in user

        response = self.client.get('/auth/profile', headers={'Accept': 'application/json'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['username'], "testuser")
        self.assertEqual(response.json['email'], "testuser@example.com")
        self.assertTrue(response.json['is_verified'])

    @patch('api.services.auth.routes.User.query.get', return_value=None)
    def test_profile_user_not_found(self, mock_get_user):
        """
        Test user profile retrieval failure when the user is not found.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = 1  # Simulate logged-in user

        response = self.client.get('/auth/profile')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json['error'], 'User not found')

    @patch('api.services.auth.routes.auth_service.process_oauth_callback')
    def test_google_callback_success(self, mock_oauth_callback):
        """
        Test successful handling of Google OAuth callback.
        """
        mock_oauth_callback.return_value = MagicMock(user_id=1, username="testuser")

        response = self.client.get('/auth/login/google/callback')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/product/portal', response.location)

    @patch('api.services.auth.routes.auth_service.process_oauth_callback', side_effect=Exception("OAuth callback failed"))
    def test_google_callback_failure(self, mock_oauth_callback):
        """
        Test failure of Google OAuth callback.
        """
        response = self.client.get('/auth/login/google/callback')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/auth/login', response.location)

    @patch('api.services.auth.routes.auth_service.process_oauth_signup')
    def test_google_signup_callback_success(self, mock_oauth_signup):
        """
        Test successful handling of Google OAuth signup callback.
        """
        mock_oauth_signup.return_value = MagicMock(user_id=1, username="newuser")

        response = self.client.get('/auth/signup/google/callback')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/auth/profile', response.location)

    @patch('api.services.auth.routes.auth_service.process_oauth_signup', side_effect=Exception("OAuth signup failed"))
    def test_google_signup_callback_failure(self, mock_oauth_signup):
        """
        Test failure of Google OAuth signup callback.
        """
        response = self.client.get('/auth/signup/google/callback')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/auth/register', response.location)


if __name__ == "__main__":
    unittest.main()
