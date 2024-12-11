# backend/tests/api/utils/test_invitation_email.py
import unittest
from unittest.mock import patch, MagicMock
from flask_mail import Message
from api.utils.invitation_email import send_email


class TestInvitationEmail(unittest.TestCase):
    @patch('api.utils.invitation_email.mail.send')
    def test_send_email_success(self, mock_mail_send):
        """
        Test that an email is successfully sent.
        """
        mock_mail_send.return_value = None  # Simulate successful email sending
        
        send_email(
            title="Test Email",
            recipients=["test@example.com"],
            content="This is a test email."
        )
        mock_mail_send.assert_called_once()
        sent_message = mock_mail_send.call_args[0][0]
        self.assertEqual(sent_message.subject, "Test Email")
        self.assertEqual(sent_message.recipients, ["test@example.com"])
        self.assertEqual(sent_message.body, "This is a test email.")

    @patch('api.utils.invitation_email.mail.send', side_effect=Exception("Mail server error"))
    def test_send_email_failure(self, mock_mail_send):
        """
        Test that an exception during email sending is handled gracefully.
        """
        with self.assertLogs(level="ERROR") as log:
            send_email(
                title="Test Email",
                recipients=["test@example.com"],
                content="This is a test email."
            )
        self.assertIn("Error sending email", log.output[0])
        mock_mail_send.assert_called_once()

    def test_send_email_missing_recipients(self):
        """
        Test that sending an email with no recipients does not proceed.
        """
        with self.assertRaises(ValueError):
            send_email(
                title="Test Email",
                recipients=[],  # No recipients
                content="This is a test email."
            )

    def test_send_email_invalid_recipient_format(self):
        """
        Test that an invalid recipient email raises a ValueError.
        """
        with self.assertRaises(ValueError):
            send_email(
                title="Test Email",
                recipients=["invalid-email"],  # Invalid email format
                content="This is a test email."
            )

    @patch('api.utils.invitation_email.mail.send', return_value=None)
    def test_send_email_multiple_recipients(self, mock_mail_send):
        """
        Test sending an email to multiple recipients.
        """
        send_email(
            title="Test Email",
            recipients=["user1@example.com", "user2@example.com"],
            content="This is a test email to multiple recipients."
        )
        mock_mail_send.assert_called_once()
        sent_message = mock_mail_send.call_args[0][0]
        self.assertEqual(sent_message.subject, "Test Email")
        self.assertEqual(sent_message.recipients, ["user1@example.com", "user2@example.com"])
        self.assertEqual(sent_message.body, "This is a test email to multiple recipients.")

    @patch('api.utils.invitation_email.mail.send', side_effect=Exception("SMTP connection failed"))
    def test_send_email_smtp_failure(self, mock_mail_send):
        """
        Test handling of SMTP connection failures during email sending.
        """
        with self.assertLogs(level="ERROR") as log:
            send_email(
                title="SMTP Test",
                recipients=["test@example.com"],
                content="Testing SMTP failure handling."
            )
        self.assertIn("Error sending email", log.output[0])
        mock_mail_send.assert_called_once()


if __name__ == "__main__":
    unittest.main()
