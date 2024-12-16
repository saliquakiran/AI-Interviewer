# backend/tests/api/services/test_auth/test_logic.py
import unittest
from unittest.mock import patch, MagicMock
from api.services.auth.logic import AuthenticationService, AuthenticationError
from api.models.users.user import User
from api.extensions import db


class TestAuthenticationService(unittest.TestCase):
    def setUp(self):
        """
        Set up the AuthenticationService instance and database.
        """
        self.auth_service = AuthenticationService()

    @patch('api.services.auth.logic.os.getenv', side_effect=lambda key: "test-google-client-id" if key == 'GOOGLE_CLIENT_ID' else "test-google-client-secret")
    @patch('api.services.auth.logic.oauth.register')
    def test_google_oauth_setup_success(self, mock_register, mock_getenv):
        """
        Test successful setup of Google OAuth.
        """
        self.auth_service._setup_google_oauth()
        mock_register.assert_called_once_with(
            name='google',
            client_id="test-google-client-id",
            client_secret="test-google-client-secret",
            server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
            client_kwargs={
                'scope': 'openid email profile',
                'prompt': 'select_account'
            }
        )

    @patch('api.services.auth.logic.os.getenv', return_value=None)
    def test_google_oauth_setup_missing_credentials(self, mock_getenv):
        """
        Test Google OAuth setup fails when credentials are missing.
        """
        with self.assertRaises(AuthenticationError) as context:
            self.auth_service._setup_google_oauth()
        self.assertEqual(context.exception.code, "OAUTH_CONFIG_ERROR")

    @patch('api.services.auth.logic.AuthenticationService.google')
    def test_initiate_google_oauth_success(self, mock_google):
        """
        Test successful initiation of Google OAuth.
        """
        mock_google.authorize_redirect.return_value = "redirect-url"
        redirect_url = self.auth_service.initiate_google_oauth("test-redirect-uri")
        mock_google.authorize_redirect.assert_called_once_with("test-redirect-uri")
        self.assertEqual(redirect_url, "redirect-url")

    @patch('api.services.auth.logic.AuthenticationService.google', side_effect=Exception("OAuth initiation failed"))
    def test_initiate_google_oauth_failure(self, mock_google):
        """
        Test failure to initiate Google OAuth.
        """
        with self.assertRaises(AuthenticationError) as context:
            self.auth_service.initiate_google_oauth("test-redirect-uri")
        self.assertEqual(context.exception.code, "OAUTH_INIT_ERROR")

    @patch('api.services.auth.logic.AuthenticationService.google')
    def test_process_oauth_callback_success(self, mock_google):
        """
        Test successful processing of Google OAuth callback.
        """
        mock_google.authorize_access_token.return_value = {"access_token": "valid-token"}
        mock_google.get.return_value.json.return_value = {
            "email": "user@example.com",
            "name": "Test User",
            "email_verified": True
        }

        with patch.object(self.auth_service, 'process_oauth_login') as mock_process_oauth_login:
            mock_process_oauth_login.return_value = MagicMock()
            user = self.auth_service.process_oauth_callback()

        mock_google.authorize_access_token.assert_called_once()
        mock_google.get.assert_called_once_with('https://www.googleapis.com/oauth2/v3/userinfo')
        mock_process_oauth_login.assert_called_once_with({
            'email': "user@example.com",
            'username': "Test User",
            'is_verified': True
        })
        self.assertIsNotNone(user)

    @patch('api.services.auth.logic.AuthenticationService.google.authorize_access_token', return_value=None)
    def test_process_oauth_callback_no_token(self, mock_authorize_access_token):
        """
        Test failure when no token is received during OAuth callback.
        """
        with self.assertRaises(AuthenticationError) as context:
            self.auth_service.process_oauth_callback()
        self.assertEqual(context.exception.code, "OAUTH_TOKEN_ERROR")

    @patch('api.services.auth.logic.AuthenticationService.google.get', return_value=None)
    def test_process_oauth_callback_no_userinfo(self, mock_get):
        """
        Test failure when user info cannot be retrieved from Google during OAuth callback.
        """
        with self.assertRaises(AuthenticationError) as context:
            self.auth_service.process_oauth_callback()
        self.assertEqual(context.exception.code, "OAUTH_USERINFO_ERROR")

    @patch('api.services.auth.logic.User.query.filter_by')
    def test_authenticate_user_success(self, mock_filter_by):
        """
        Test successful user authentication.
        """
        user = MagicMock()
        user.is_active = True
        user.is_verified = True
        user.check_password.return_value = True
        mock_filter_by.return_value.first.return_value = user

        authenticated_user, success = self.auth_service.authenticate_user("user@example.com", "password")
        self.assertTrue(success)
        self.assertEqual(authenticated_user, user)

    @patch('api.services.auth.logic.User.query.filter_by')
    def test_authenticate_user_invalid_credentials(self, mock_filter_by):
        """
        Test failure when credentials are invalid.
        """
        mock_filter_by.return_value.first.return_value = None
        with self.assertRaises(AuthenticationError) as context:
            self.auth_service.authenticate_user("user@example.com", "wrong-password")
        self.assertEqual(context.exception.code, "INVALID_CREDENTIALS")

    @patch('api.services.auth.logic.User.query.filter_by')
    def test_authenticate_user_inactive_account(self, mock_filter_by):
        """
        Test failure when the user's account is inactive.
        """
        user = MagicMock()
        user.is_active = False
        mock_filter_by.return_value.first.return_value = user

        with self.assertRaises(AuthenticationError) as context:
            self.auth_service.authenticate_user("user@example.com", "password")
        self.assertEqual(context.exception.code, "INACTIVE_ACCOUNT")

    @patch('api.services.auth.logic.User.query.filter_by')
    def test_register_new_user_success(self, mock_filter_by):
        """
        Test successful registration of a new user.
        """
        mock_filter_by.return_value.first.return_value = None

        with patch.object(self.auth_service, '_send_verification_email') as mock_send_email, \
             patch('api.services.auth.logic.db.session.add') as mock_add, \
             patch('api.services.auth.logic.db.session.commit') as mock_commit:
            user_data = {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "password123"
            }
            new_user = self.auth_service.register_new_user(user_data)
            self.assertEqual(new_user.username, "newuser")
            self.assertEqual(new_user.email, "newuser@example.com")
            mock_send_email.assert_called_once()
            mock_add.assert_called_once()
            mock_commit.assert_called_once()

    @patch('api.services.auth.logic.User.query.filter_by')
    def test_register_new_user_existing_email(self, mock_filter_by):
        """
        Test failure to register a new user with an already registered email.
        """
        mock_filter_by.return_value.first.return_value = MagicMock()

        user_data = {
            "username": "newuser",
            "email": "existing@example.com",
            "password": "password123"
        }
        with self.assertRaises(AuthenticationError) as context:
            self.auth_service.register_new_user(user_data)
        self.assertEqual(context.exception.code, "EMAIL_TAKEN")


if __name__ == "__main__":
    unittest.main()
