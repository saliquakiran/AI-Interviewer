import unittest
from run import app  # Import the Flask app instance from run.py
from flask import session

class InterviewTemplateTestCase(unittest.TestCase):
    """Tests for the interview templates rendering correctly."""

    def setUp(self):
        """Set up the test client and mock data."""
        app.testing = True
        self.client = app.test_client()
        self.interview_data = {
            "interview_id": "123",
            "title": "Mock Interview",
            "description": "This is a mock interview description.",
        }
        self.participant_data = {
            "participant_id": "456",
            "email": "test@example.com"
        }
        self.product_data = {
            "product_id": "789",
            "product_name": "Mock Product"
        }
        self.questions = [
            {"question_id": "q1", "question": "What is your name?"},
            {"question_id": "q2", "question": "Why do you want this job?"},
        ]

    def test_participate_template(self):
        """Test the participate route renders the participate.html template."""
        with self.client.session_transaction() as session:
            session['participant_id'] = self.participant_data['participant_id']

        response = self.client.get(f"/interview/{self.interview_data['interview_id']}/participate")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.interview_data["title"].encode(), response.data)
        self.assertIn(self.participant_data["email"].encode(), response.data)
        self.assertIn(b"Begin Interview", response.data)
        self.assertIn(b"Start Recording", response.data)

    def test_portal_template(self):
        """Test the portal route renders the portal.html template."""
        response = self.client.get(f"/interview/portal/{self.product_data['product_id']}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.product_data["product_name"].encode(), response.data)
        self.assertIn(b"Create New Interview", response.data)
        self.assertIn(b"Manage Participants", response.data)
        self.assertIn(b"View Responses", response.data)
        self.assertIn(b"Edit Questions", response.data)

    def test_questions_template(self):
        """Test the questions route renders the questions.html template."""
        response = self.client.get(f"/interview/{self.interview_data['interview_id']}/questions")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Edit Interview Questions", response.data)
        self.assertIn(b"Add Question", response.data)
        self.assertIn(b"Save Questions", response.data)
        for question in self.questions:
            self.assertIn(question["question"].encode(), response.data)

    def test_responses_template(self):
        """Test the responses route renders the responses.html template."""
        response = self.client.get(f"/interview/{self.interview_data['interview_id']}/responses")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.interview_data["title"].encode(), response.data)
        self.assertIn(b"Analyze Responses", response.data)
        for question in self.questions:
            self.assertIn(question["question"].encode(), response.data)

    def test_invalid_route(self):
        """Test invalid interview route returns 404."""
        response = self.client.get("/interview/invalid_id/participate")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Resource not found", response.data)

if __name__ == "__main__":
    unittest.main()
