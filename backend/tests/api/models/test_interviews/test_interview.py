# backend/tests/api/models/test_interviews/test_interview.py
import unittest
from api.models.interviews.interview import Interview
from api.models.users.user import User
from api.models.products.product import Product
from api.extensions import db
from datetime import datetime
import uuid


class TestInterviewModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        # Create a test user and product
        self.user = User(user_id=str(uuid.uuid4()), username="testuser", email="testuser@example.com")
        self.product = Product(
            product_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_name="Test Product"
        )
        db.session.add(self.user)
        db.session.add(self.product)
        db.session.commit()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_interview(self):
        """
        Test creating a new interview instance and saving it to the database.
        """
        interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Test Interview",
            description="This is a test interview."
        )
        db.session.add(interview)
        db.session.commit()

        saved_interview = Interview.query.first()

        self.assertIsNotNone(saved_interview)
        self.assertEqual(saved_interview.title, "Test Interview")
        self.assertEqual(saved_interview.description, "This is a test interview.")
        self.assertEqual(saved_interview.creator, self.user.user_id)
        self.assertEqual(saved_interview.product_id, self.product.product_id)

    def test_null_creator(self):
        """
        Test that creating an Interview without a creator raises an error.
        """
        with self.assertRaises(Exception):
            interview = Interview(
                interview_id=str(uuid.uuid4()),
                creator=None,
                product_id=self.product.product_id,
                title="Test Interview Without Creator",
                description="This should fail."
            )
            db.session.add(interview)
            db.session.commit()

    def test_null_product_id(self):
        """
        Test that creating an Interview without a product_id raises an error.
        """
        with self.assertRaises(Exception):
            interview = Interview(
                interview_id=str(uuid.uuid4()),
                creator=self.user.user_id,
                product_id=None,
                title="Test Interview Without Product",
                description="This should fail."
            )
            db.session.add(interview)
            db.session.commit()

    def test_null_title(self):
        """
        Test that creating an Interview without a title raises an error.
        """
        with self.assertRaises(Exception):
            interview = Interview(
                interview_id=str(uuid.uuid4()),
                creator=self.user.user_id,
                product_id=self.product.product_id,
                title=None,
                description="This should fail."
            )
            db.session.add(interview)
            db.session.commit()

    def test_empty_title(self):
        """
        Test that creating an Interview with an empty title raises an error.
        """
        with self.assertRaises(Exception):
            interview = Interview(
                interview_id=str(uuid.uuid4()),
                creator=self.user.user_id,
                product_id=self.product.product_id,
                title="",
                description="This should fail."
            )
            db.session.add(interview)
            db.session.commit()

    def test_optional_description(self):
        """
        Test that the description field is optional when creating an Interview.
        """
        interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Test Interview Without Description"
        )
        db.session.add(interview)
        db.session.commit()

        saved_interview = Interview.query.first()
        self.assertIsNotNone(saved_interview)
        self.assertEqual(saved_interview.description, None)

    def test_relationship_with_user(self):
        """
        Test the relationship between Interview and User models.
        """
        interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Test User Relationship"
        )
        db.session.add(interview)
        db.session.commit()

        saved_interview = Interview.query.first()
        self.assertEqual(saved_interview.creator, self.user.user_id)

    def test_relationship_with_product(self):
        """
        Test the relationship between Interview and Product models.
        """
        interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Test Product Relationship"
        )
        db.session.add(interview)
        db.session.commit()

        saved_interview = Interview.query.first()
        self.assertEqual(saved_interview.product_id, self.product.product_id)

    def test_cascade_delete_user(self):
        """
        Test that deleting a User cascades to delete associated Interviews.
        """
        interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Cascade Delete User"
        )
        db.session.add(interview)
        db.session.commit()

        db.session.delete(self.user)
        db.session.commit()

        self.assertIsNone(Interview.query.first())

    def test_cascade_delete_product(self):
        """
        Test that deleting a Product cascades to delete associated Interviews.
        """
        interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Cascade Delete Product"
        )
        db.session.add(interview)
        db.session.commit()

        db.session.delete(self.product)
        db.session.commit()

        self.assertIsNone(Interview.query.first())

    def test_duplicate_interview_ids(self):
        """
        Test that creating multiple Interviews with the same ID raises an error.
        """
        interview_id = str(uuid.uuid4())
        interview1 = Interview(
            interview_id=interview_id,
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Interview 1"
        )
        interview2 = Interview(
            interview_id=interview_id,
            creator=self.user.user_id,
            product_id=self.product.product_id,
            title="Interview 2"
        )
        db.session.add(interview1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(interview2)
            db.session.commit()


if __name__ == "__main__":
    unittest.main()
