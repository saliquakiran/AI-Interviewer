import unittest
from run import app  # Import the Flask app instance from run.py
from flask import session

class InvitationTemplateTestCase(unittest.TestCase):
    """Tests for the invitation management template (manage.html)."""

    def setUp(self):
        """Set up the test client and mock data."""
        app.testing = True
        self.client = app.test_client()
        self.interview_data = {
            "interview_id": "123",
            "title": "Mock Interview"
        }
        self.participants = [
            {
                "email": "participant1@example.com",
                "created_at": "December 15, 2024",
                "invitation_token": "token123"
            },
            {
                "email": "participant2@example.com",
                "created_at": "December 14, 2024",
                "invitation_token": "token456"
            }
        ]

    def test_manage_invitation_template(self):
        """Test the manage route renders the manage.html template correctly."""
        # Mock a valid interview with participants
        with self.client.session_transaction() as session:
            session['interview_id'] = self.interview_data['interview_id']

        response = self.client.get(f"/invitation/manage/{self.interview_data['interview_id']}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.interview_data["title"].encode(), response.data)
        self.assertIn(b"Manage Participants", response.data)
        self.assertIn(b"Invite Participant", response.data)

        # Check participant details
        for participant in self.participants:
            self.assertIn(participant["email"].encode(), response.data)
            self.assertIn(participant["created_at"].encode(), response.data)
            self.assertIn(b"Copy Link", response.data)
            self.assertIn(b"Revoke Access", response.data)

    def test_no_participants(self):
        """Test when no participants exist."""
        response = self.client.get(f"/invitation/manage/{self.interview_data['interview_id']}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No participants have been invited yet.", response.data)
        self.assertIn(b"Invite Participant", response.data)

    def test_invalid_invitation_route(self):
        """Test invalid interview route returns 404."""
        response = self.client.get("/invitation/manage/invalid_id")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Resource not found", response.data)

if __name__ == "__main__":
    unittest.main()
