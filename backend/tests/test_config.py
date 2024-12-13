# backend/tests/test_config.py
import unittest
import os
from config import Config

class TestConfig(unittest.TestCase):
    def setUp(self):
        """
        Backup environment variables before the test.
        """
        self.original_env = os.environ.copy()

    def tearDown(self):
        """
        Restore environment variables after the test.
        """
        os.environ.clear()
        os.environ.update(self.original_env)

    def test_default_config_values(self):
        """
        Test that default values are set correctly when no environment variables are provided.
        """
        config = Config()

        self.assertTrue(config.DEBUG)
        self.assertEqual(config.SQLALCHEMY_DATABASE_URI, 'sqlite:///app.db')
        self.assertEqual(config.SECRET_KEY, 'dev-key-for-testing')
        self.assertEqual(config.JWT_SECRET_KEY, 'secret_key')
        self.assertEqual(config.JWT_REFRESH_SECRET_KEY, 'refresh_secret_key')
        self.assertEqual(config.SWAGGER_URL, '/docs')
        self.assertEqual(config.SWAGGER_FILE, '/static/swagger.yaml')
        self.assertIsNone(config.SENDER_EMAIL)
        self.assertIsNone(config.SENDGRID_API_KEY)
        self.assertIsNone(config.GOOGLE_CLIENT_ID)
        self.assertIsNone(config.GOOGLE_CLIENT_SECRET)
        self.assertEqual(config.SUPPORT_EMAIL, 'support@your-domain.com')
        self.assertFalse(config.OAUTHLIB_INSECURE_TRANSPORT)
        self.assertIsNone(config.OPENAI_API_KEY)
        self.assertIsNone(config.GEMINI_API_KEY)

    def test_environment_overrides(self):
        """
        Test that environment variables override default configuration values.
        """
        os.environ['DATABASE_URI'] = 'postgresql://user:password@localhost/testdb'
        os.environ['SECRET_KEY'] = 'prod-key'
        os.environ['JWT_SECRET_KEY'] = 'prod-jwt-key'
        os.environ['JWT_REFRESH_SECRET'] = 'prod-refresh-key'
        os.environ['SENDER_EMAIL'] = 'sender@example.com'
        os.environ['SENDGRID_API_KEY'] = 'sendgrid-key'
        os.environ['GOOGLE_CLIENT_ID'] = 'google-client-id'
        os.environ['GOOGLE_CLIENT_SECRET'] = 'google-client-secret'
        os.environ['SUPPORT_EMAIL'] = 'support@example.com'
        os.environ['FLASK_ENV'] = 'development'
        os.environ['OPENAI_API_KEY'] = 'openai-key'
        os.environ['GEMINI_API_KEY'] = 'gemini-key'

        config = Config()

        self.assertEqual(config.SQLALCHEMY_DATABASE_URI, 'postgresql://user:password@localhost/testdb')
        self.assertEqual(config.SECRET_KEY, 'prod-key')
        self.assertEqual(config.JWT_SECRET_KEY, 'prod-jwt-key')
        self.assertEqual(config.JWT_REFRESH_SECRET_KEY, 'prod-refresh-key')
        self.assertEqual(config.SENDER_EMAIL, 'sender@example.com')
        self.assertEqual(config.SENDGRID_API_KEY, 'sendgrid-key')
        self.assertEqual(config.GOOGLE_CLIENT_ID, 'google-client-id')
        self.assertEqual(config.GOOGLE_CLIENT_SECRET, 'google-client-secret')
        self.assertEqual(config.SUPPORT_EMAIL, 'support@example.com')
        self.assertTrue(config.OAUTHLIB_INSECURE_TRANSPORT)
        self.assertEqual(config.OPENAI_API_KEY, 'openai-key')
        self.assertEqual(config.GEMINI_API_KEY, 'gemini-key')

    def test_missing_essential_environment_variables(self):
        """
        Test behavior when essential environment variables are missing.
        """
        os.environ.pop('SECRET_KEY', None)
        os.environ.pop('JWT_SECRET_KEY', None)

        config = Config()

        self.assertEqual(config.SECRET_KEY, 'dev-key-for-testing')
        self.assertEqual(config.JWT_SECRET_KEY, 'secret_key')

    def test_boolean_env_variable(self):
        """
        Test that OAUTHLIB_INSECURE_TRANSPORT is correctly set as a boolean.
        """
        os.environ['FLASK_ENV'] = 'development'
        config = Config()
        self.assertTrue(config.OAUTHLIB_INSECURE_TRANSPORT)

        os.environ['FLASK_ENV'] = 'production'
        config = Config()
        self.assertFalse(config.OAUTHLIB_INSECURE_TRANSPORT)

    def test_empty_environment_variables(self):
        """
        Test behavior when environment variables are explicitly empty.
        """
        os.environ['DATABASE_URI'] = ''
        os.environ['SECRET_KEY'] = ''
        os.environ['JWT_SECRET_KEY'] = ''

        config = Config()

        self.assertEqual(config.SQLALCHEMY_DATABASE_URI, 'sqlite:///app.db')  # Default value
        self.assertEqual(config.SECRET_KEY, 'dev-key-for-testing')           # Default value
        self.assertEqual(config.JWT_SECRET_KEY, 'secret_key')               # Default value

    def test_partial_environment_variables(self):
        """
        Test behavior when only some environment variables are set.
        """
        os.environ['SECRET_KEY'] = 'partial-key'

        config = Config()

        self.assertEqual(config.SECRET_KEY, 'partial-key')
        self.assertEqual(config.SQLALCHEMY_DATABASE_URI, 'sqlite:///app.db')  # Default value
        self.assertEqual(config.JWT_SECRET_KEY, 'secret_key')                 # Default value

if __name__ == "__main__":
    unittest.main()
