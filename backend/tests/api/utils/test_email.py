# backend/tests/api/utils/test_email.py
import unittest
from unittest.mock import patch, MagicMock
from api.utils.email import EmailService


class TestEmailService(unittest.TestCase):
    def setUp(self):
        """
        Set up the EmailService instance and mock configuration.
        """
        self.app = MagicMock()
        self.app.config = {
            'SENDER_EMAIL': 'verified-sender@example.com',
            'SUPPORT_EMAIL': 'support@example.com'
        }
        self.service = EmailService(self.app)

    @patch('api.utils.email.SendGridAPIClient.send', return_value=MagicMock(status_code=202))
    def test_send_email_success(self, mock_send):
        """
        Test successful email sending.
        """
        result = self.service.send_email(
            to_email="test@example.com",
            subject="Test Email",
            html_content="<p>This is a test email.</p>"
        )
        self.assertTrue(result)
        mock_send.assert_called_once()

    @patch('api.utils.email.SendGridAPIClient.send', return_value=MagicMock(status_code=400))
    def test_send_email_failure_invalid_request(self, mock_send):
        """
        Test failure due to invalid email request.
        """
        result = self.service.send_email(
            to_email="invalid-email",
            subject="Test Email",
            html_content="<p>This is a test email.</p>"
        )
        self.assertFalse(result)

    @patch('api.utils.email.SendGridAPIClient.send', side_effect=Exception("SendGrid error"))
    def test_send_email_failure_sendgrid_error(self, mock_send):
        """
        Test failure due to SendGrid API error.
        """
        result = self.service.send_email(
            to_email="test@example.com",
            subject="Test Email",
            html_content="<p>This is a test email.</p>"
        )
        self.assertFalse(result)

    @patch('api.utils.email.EmailService.send_email', return_value=True)
    def test_send_verification_email_success(self, mock_send_email):
        """
        Test successful sending of verification email.
        """
        result = self.service.send_verification_email("test@example.com", "verification-token")
        self.assertTrue(result)
        mock_send_email.assert_called_once()

    @patch('api.utils.email.EmailService.send_email', return_value=False)
    def test_send_verification_email_failure(self, mock_send_email):
        """
        Test failure during sending of verification email.
        """
        result = self.service.send_verification_email("test@example.com", "verification-token")
        self.assertFalse(result)
        mock_send_email.assert_called_once()

    @patch('api.utils.email.SendGridAPIClient.send', return_value=MagicMock(status_code=202))
    def test_send_batch_invitations_success(self, mock_send):
        """
        Test successful sending of batch invitations.
        """
        invitations = [
            {"email": "user1@example.com", "invitation_token": "token1", "interview_title": "Interview 1"},
            {"email": "user2@example.com", "invitation_token": "token2", "interview_title": "Interview 2"}
        ]
        result = self.service.send_batch_interview_invitations(invitations)
        self.assertTrue(result["user1@example.com"])
        self.assertTrue(result["user2@example.com"])
        self.assertEqual(mock_send.call_count, 2)

    @patch('api.utils.email.SendGridAPIClient.send', return_value=MagicMock(status_code=400))
    def test_send_batch_invitations_partial_failure(self, mock_send):
        """
        Test partial failure during sending of batch invitations.
        """
        invitations = [
            {"email": "user1@example.com", "invitation_token": "token1", "interview_title": "Interview 1"},
            {"email": "user2@example.com", "invitation_token": "token2", "interview_title": "Interview 2"}
        ]
        result = self.service.send_batch_interview_invitations(invitations)
        self.assertFalse(result["user1@example.com"])
        self.assertFalse(result["user2@example.com"])
        self.assertEqual(mock_send.call_count, 2)

    @patch('api.utils.email.SendGridAPIClient.send', side_effect=Exception("SendGrid error"))
    def test_send_batch_invitations_failure(self, mock_send):
        """
        Test failure during batch invitation sending due to SendGrid error.
        """
        invitations = [
            {"email": "user1@example.com", "invitation_token": "token1", "interview_title": "Interview 1"},
            {"email": "user2@example.com", "invitation_token": "token2", "interview_title": "Interview 2"}
        ]
        result = self.service.send_batch_interview_invitations(invitations)
        self.assertFalse(result["user1@example.com"])
        self.assertFalse(result["user2@example.com"])
        self.assertEqual(mock_send.call_count, 2)


if __name__ == "__main__":
    unittest.main()
