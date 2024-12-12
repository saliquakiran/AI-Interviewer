import unittest
from run import app  # Import your Flask app instance from run.py

class AuthTemplateTestCase(unittest.TestCase):
    """Tests for the auth templates rendering correctly."""
    
    def setUp(self):
        app.testing = True
        self.client = app.test_client()

    def test_login_template(self):
        """Test the login route renders the login template."""
        response = self.client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Login to Your Account", response.data)
        self.assertIn(b"Username or Email", response.data)
        self.assertIn(b"Forgot your password?", response.data)

    def test_register_template(self):
        """Test the register route renders the register template."""
        response = self.client.get('/auth/register')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Create an Account", response.data)
        self.assertIn(b"Username", response.data)
        self.assertIn(b"Email", response.data)
        self.assertIn(b"Password", response.data)

    def test_forgot_password_template(self):
        """Test the forgot password route renders the forgot_password template."""
        response = self.client.get('/auth/forgot_password')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Reset Your Password", response.data)
        self.assertIn(b"Enter your email address", response.data)
        self.assertIn(b"Send Reset Link", response.data)

    def test_reset_password_template(self):
        """Test the reset password route renders the reset_password template."""
        response = self.client.get('/auth/reset_password')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Set New Password", response.data)
        self.assertIn(b"New Password", response.data)
        self.assertIn(b"Reset Password", response.data)

    def test_profile_template(self):
        """Test the profile route renders the profile template."""
        # Assuming the user is logged in. Mocking session data may be needed.
        with self.client.session_transaction() as session:
            session['user_id'] = '123'  # Mock user session data
            
        response = self.client.get('/auth/profile')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your Profile", response.data)
        self.assertIn(b"Account Information", response.data)
        self.assertIn(b"Change Password", response.data)

if __name__ == "__main__":
    unittest.main()
