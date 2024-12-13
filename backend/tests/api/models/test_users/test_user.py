# backend/tests/api/models/test_users/test_user.py
import unittest
from datetime import datetime, timedelta, timezone
from itsdangerous import SignatureExpired, BadSignature
from api.models.users.user import User
from api.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
import uuid


class TestUserModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_user(self):
        """
        Test creating a new user instance and saving it to the database.
        """
        user = User(
            username="testuser",
            email="testuser@example.com",
            is_active=True,
            is_verified=False
        )
        db.session.add(user)
        db.session.commit()

        saved_user = User.query.first()

        self.assertIsNotNone(saved_user)
        self.assertEqual(saved_user.username, "testuser")
        self.assertEqual(saved_user.email, "testuser@example.com")
        self.assertTrue(saved_user.is_active)
        self.assertFalse(saved_user.is_verified)

    def test_set_password(self):
        """
        Test setting a password and ensuring it is hashed correctly.
        """
        user = User(
            username="passworduser",
            email="passworduser@example.com"
        )
        user.set_password("SecurePassword123")
        self.assertIsNotNone(user.password_hash)
        self.assertTrue(check_password_hash(user.password_hash, "SecurePassword123"))

    def test_check_password(self):
        """
        Test checking a password against a hashed password.
        """
        user = User(
            username="checkpassworduser",
            email="checkpassworduser@example.com"
        )
        user.set_password("SecurePassword123")
        self.assertTrue(user.check_password("SecurePassword123"))
        self.assertFalse(user.check_password("WrongPassword"))

    def test_check_password_no_password_set(self):
        """
        Test password check for a user without a password hash set.
        """
        user = User(
            username="nopassworduser",
            email="nopassworduser@example.com"
        )
        self.assertFalse(user.check_password("AnyPassword"))

    def test_generate_verification_token(self):
        """
        Test generating a verification token for a user.
        """
        user = User(
            username="verifyuser",
            email="verifyuser@example.com"
        )
        token = user.generate_verification_token()
        self.assertIsNotNone(token)

    def test_verify_email_token_success(self):
        """
        Test verifying a valid email verification token.
        """
        user = User(
            username="verifyuser",
            email="verifyuser@example.com"
        )
        db.session.add(user)
        db.session.commit()

        token = user.generate_verification_token()
        verified_user = User.verify_email_token(token)
        self.assertEqual(verified_user.email, "verifyuser@example.com")

    def test_verify_email_token_expired(self):
        """
        Test verifying an expired email verification token.
        """
        user = User(
            username="expiredtokenuser",
            email="expiredtoken@example.com"
        )
        db.session.add(user)
        db.session.commit()

        token = user.generate_verification_token()
        with self.assertRaises(SignatureExpired):
            User.verify_email_token(token, expiration=-1)

    def test_verify_email_token_invalid(self):
        """
        Test verifying an invalid email verification token.
        """
        verified_user = User.verify_email_token("invalid-token")
        self.assertIsNone(verified_user)

    def test_generate_password_reset_token(self):
        """
        Test generating a password reset token for a user.
        """
        user = User(
            username="resetuser",
            email="resetuser@example.com"
        )
        token = user.generate_password_reset_token()
        self.assertIsNotNone(token)

    def test_verify_reset_token_success(self):
        """
        Test verifying a valid password reset token.
        """
        user = User(
            username="resetuser",
            email="resetuser@example.com"
        )
        db.session.add(user)
        db.session.commit()

        token = user.generate_password_reset_token()
        verified_user = User.verify_reset_token(token)
        self.assertEqual(verified_user.email, "resetuser@example.com")

    def test_verify_reset_token_expired(self):
        """
        Test verifying an expired password reset token.
        """
        user = User(
            username="expiredresetuser",
            email="expiredresetuser@example.com"
        )
        db.session.add(user)
        db.session.commit()

        token = user.generate_password_reset_token()
        with self.assertRaises(SignatureExpired):
            User.verify_reset_token(token, expiration=-1)

    def test_verify_reset_token_invalid(self):
        """
        Test verifying an invalid password reset token.
        """
        verified_user = User.verify_reset_token("invalid-token")
        self.assertIsNone(verified_user)

    def test_update_last_login(self):
        """
        Test updating the last login timestamp for a user.
        """
        user = User(
            username="lastloginuser",
            email="lastloginuser@example.com"
        )
        db.session.add(user)
        db.session.commit()

        user.update_last_login()
        self.assertIsNotNone(user.last_login)
        self.assertAlmostEqual(
            user.last_login,
            datetime.now(timezone.utc),
            delta=timedelta(seconds=1)
        )

    def test_is_authenticated(self):
        """
        Test the is_authenticated property.
        """
        user = User(
            username="authuser",
            email="authuser@example.com",
            is_active=True,
            is_verified=True
        )
        self.assertTrue(user.is_authenticated)

        user.is_active = False
        self.assertFalse(user.is_authenticated)

        user.is_active = True
        user.is_verified = False
        self.assertFalse(user.is_authenticated)


if __name__ == "__main__":
    unittest.main()
