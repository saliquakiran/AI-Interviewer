# backend/tests/api/services/test_analytics/test_schemas.py
import unittest
from marshmallow.exceptions import ValidationError
from api.services.analytics.schemas import AnalysisResultSchema


class TestAnalysisResultSchema(unittest.TestCase):
    def setUp(self):
        """
        Set up the schema instance for testing.
        """
        self.schema = AnalysisResultSchema()

    def test_valid_serialization(self):
        """
        Test that valid input data is serialized correctly.
        """
        valid_data = {
            "interview_id": "12345",
            "key_themes": ["theme1", "theme2", "theme3"],
            "sentiment": {
                "overall": 0.8,
                "explanation": "Positive sentiment"
            },
            "summary": "This is a summary of the interview."
        }

        serialized_data = self.schema.dump(valid_data)

        self.assertEqual(serialized_data["interview_id"], "12345")
        self.assertEqual(serialized_data["key_themes"], ["theme1", "theme2", "theme3"])
        self.assertEqual(serialized_data["sentiment"]["overall"], 0.8)
        self.assertEqual(serialized_data["summary"], "This is a summary of the interview.")

    def test_missing_fields(self):
        """
        Test that missing fields in the data do not raise errors during serialization.
        """
        partial_data = {
            "interview_id": "12345",
            "key_themes": ["theme1", "theme2"]
            # Missing sentiment and summary fields
        }

        serialized_data = self.schema.dump(partial_data)

        self.assertEqual(serialized_data["interview_id"], "12345")
        self.assertEqual(serialized_data["key_themes"], ["theme1", "theme2"])
        self.assertNotIn("sentiment", serialized_data)
        self.assertNotIn("summary", serialized_data)

    def test_empty_fields(self):
        """
        Test that empty fields are serialized correctly without errors.
        """
        data_with_empty_fields = {
            "interview_id": "12345",
            "key_themes": [],
            "sentiment": {},
            "summary": ""
        }

        serialized_data = self.schema.dump(data_with_empty_fields)

        self.assertEqual(serialized_data["interview_id"], "12345")
        self.assertEqual(serialized_data["key_themes"], [])
        self.assertEqual(serialized_data["sentiment"], {})
        self.assertEqual(serialized_data["summary"], "")

    def test_invalid_data_types(self):
        """
        Test that invalid data types raise a ValidationError.
        """
        invalid_data = {
            "interview_id": 12345,  # Should be a string
            "key_themes": "theme1, theme2",  # Should be a list
            "sentiment": "positive sentiment",  # Should be a dictionary
            "summary": 12345  # Should be a string
        }

        with self.assertRaises(ValidationError):
            self.schema.dump(invalid_data)

    def test_serialization_of_extra_fields(self):
        """
        Test that extra fields in input data are ignored during serialization.
        """
        data_with_extra_fields = {
            "interview_id": "12345",
            "key_themes": ["theme1", "theme2"],
            "sentiment": {
                "overall": 0.8,
                "explanation": "Positive sentiment"
            },
            "summary": "This is a summary.",
            "extra_field": "This should not be included"
        }

        serialized_data = self.schema.dump(data_with_extra_fields)

        self.assertEqual(serialized_data["interview_id"], "12345")
        self.assertEqual(serialized_data["key_themes"], ["theme1", "theme2"])
        self.assertEqual(serialized_data["sentiment"]["overall"], 0.8)
        self.assertEqual(serialized_data["summary"], "This is a summary.")
        self.assertNotIn("extra_field", serialized_data)

    def test_load_dump_only_fields(self):
        """
        Test that dump-only fields cannot be loaded.
        """
        input_data = {
            "interview_id": "12345",  # Dump-only field
            "key_themes": ["theme1", "theme2"],  # Dump-only field
            "sentiment": {
                "overall": 0.8,
                "explanation": "Positive sentiment"
            },  # Dump-only field
            "summary": "This is a summary."  # Dump-only field
        }

        with self.assertRaises(ValidationError):
            self.schema.load(input_data)

    def test_partial_loading(self):
        """
        Test partial loading of data (not allowed for dump-only schema).
        """
        partial_data = {
            "key_themes": ["theme1", "theme2"]
        }

        with self.assertRaises(ValidationError):
            self.schema.load(partial_data)

    def test_invalid_sentiment_structure(self):
        """
        Test invalid structure for the sentiment field.
        """
        invalid_sentiment_data = {
            "interview_id": "12345",
            "key_themes": ["theme1", "theme2"],
            "sentiment": ["invalid", "structure"],  # Should be a dictionary
            "summary": "This is a summary."
        }

        with self.assertRaises(ValidationError):
            self.schema.dump(invalid_sentiment_data)


if __name__ == "__main__":
    unittest.main()
