# backend/tests/api/services/test_interview/test_schemas.py
import unittest
from marshmallow.exceptions import ValidationError
from api.services.interviews.schemas import InterviewSchema, QuestionSchema


class TestInterviewSchema(unittest.TestCase):
    def setUp(self):
        """
        Set up schema instances for testing.
        """
        self.schema = InterviewSchema()

    def test_valid_interview_serialization(self):
        """
        Test that valid interview data is serialized correctly.
        """
        valid_data = {
            "interview_id": "12345",
            "product_id": "product123",
            "title": "Test Interview",
            "description": "A test interview",
            "questions": [
                {"question_id": "1", "question": "What is your name?", "interview_id": "12345"}
            ]
        }
        serialized_data = self.schema.dump(valid_data)
        self.assertEqual(serialized_data["interview_id"], "12345")
        self.assertEqual(serialized_data["product_id"], "product123")
        self.assertEqual(serialized_data["title"], "Test Interview")
        self.assertEqual(serialized_data["description"], "A test interview")
        self.assertEqual(len(serialized_data["questions"]), 1)

    def test_valid_interview_deserialization(self):
        """
        Test that valid interview data is deserialized correctly.
        """
        valid_data = {
            "product_id": "product123",
            "title": "Test Interview",
            "description": "A test interview"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertEqual(deserialized_data["product_id"], "product123")
        self.assertEqual(deserialized_data["title"], "Test Interview")
        self.assertEqual(deserialized_data["description"], "A test interview")

    def test_missing_required_fields(self):
        """
        Test that missing required fields raise a ValidationError.
        """
        invalid_data = {
            "description": "A test interview"
            # Missing product_id and title
        }
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("product_id", context.exception.messages)
        self.assertIn("title", context.exception.messages)

    def test_invalid_title_length(self):
        """
        Test that a title exceeding max length raises a ValidationError.
        """
        invalid_data = {
            "product_id": "product123",
            "title": "a" * 256,  # Title longer than 255 characters
            "description": "A test interview"
        }
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("title", context.exception.messages)

    def test_optional_description(self):
        """
        Test that description is optional.
        """
        valid_data = {
            "product_id": "product123",
            "title": "Test Interview"
            # No description provided
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertNotIn("description", deserialized_data)

    def test_extra_fields_ignored(self):
        """
        Test that extra fields in input data are ignored during deserialization.
        """
        valid_data = {
            "product_id": "product123",
            "title": "Test Interview",
            "extra_field": "This should be ignored"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertNotIn("extra_field", deserialized_data)


class TestQuestionSchema(unittest.TestCase):
    def setUp(self):
        """
        Set up schema instances for testing.
        """
        self.schema = QuestionSchema()

    def test_valid_question_serialization(self):
        """
        Test that valid question data is serialized correctly.
        """
        valid_data = {
            "question_id": "1",
            "question": "What is your name?",
            "interview_id": "12345"
        }
        serialized_data = self.schema.dump(valid_data)
        self.assertEqual(serialized_data["question_id"], "1")
        self.assertEqual(serialized_data["question"], "What is your name?")
        self.assertEqual(serialized_data["interview_id"], "12345")

    def test_valid_question_deserialization(self):
        """
        Test that valid question data is deserialized correctly.
        """
        valid_data = {
            "question": "What is your name?"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertEqual(deserialized_data["question"], "What is your name?")

    def test_missing_question_field(self):
        """
        Test that missing the required 'question' field raises a ValidationError.
        """
        invalid_data = {}
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("question", context.exception.messages)

    def test_empty_question_field(self):
        """
        Test that an empty 'question' field raises a ValidationError.
        """
        invalid_data = {"question": ""}
        with self.assertRaises(ValidationError) as context:
            self.schema.load(invalid_data)
        self.assertIn("question", context.exception.messages)

    def test_extra_fields_ignored(self):
        """
        Test that extra fields in input data are ignored during deserialization.
        """
        valid_data = {
            "question": "What is your name?",
            "extra_field": "This should be ignored"
        }
        deserialized_data = self.schema.load(valid_data)
        self.assertNotIn("extra_field", deserialized_data)


if __name__ == "__main__":
    unittest.main()
