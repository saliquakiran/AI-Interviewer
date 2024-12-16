# backend/tests/api/services/test_invitation/test_logic.py
import unittest
from unittest.mock import patch, MagicMock
from api.services.invitations.logic import InvitationService, InvitationError
from api.models.invitations.invitation import Invitation
from api.models.interviews.participant import Participant
from api.models.interviews.interview import Interview
from api.extensions import db
from datetime import datetime, timezone, timedelta
import uuid


class TestInvitationService(unittest.TestCase):
    def setUp(self):
        """
        Set up the InvitationService instance.
        """
        self.service = InvitationService()

    @patch('api.services.invitations.logic.URLSafeTimedSerializer.dumps', return_value="test-token")
    def test_generate_invitation_token_success(self, mock_dumps):
        """
        Test successful generation of an invitation token.
        """
        with patch('api.services.invitations.logic.current_app') as mock_app:
            mock_app.config = {'SECRET_KEY': 'test-secret'}
            token = self.service.generate_invitation_token()
            self.assertEqual(token, "test-token")

    @patch('api.services.invitations.logic.URLSafeTimedSerializer.dumps', side_effect=Exception("Token generation failed"))
    def test_generate_invitation_token_failure(self, mock_dumps):
        """
        Test failure to generate an invitation token.
        """
        with patch('api.services.invitations.logic.current_app') as mock_app:
            mock_app.config = {'SECRET_KEY': 'test-secret'}
            with self.assertRaises(InvitationError) as context:
                self.service.generate_invitation_token()
            self.assertEqual(context.exception.code, "TOKEN_GENERATION_ERROR")

    @patch('api.services.invitations.logic.db.session.commit')
    @patch('api.services.invitations.logic.Interview.query.get')
    @patch('api.services.invitations.logic.Participant.query.filter_by')
    @patch('api.services.invitations.logic.Invitation.query.filter_by')
    def test_create_bulk_invitations_success(
        self, mock_invitation_filter, mock_participant_filter, mock_interview_get, mock_commit
    ):
        """
        Test successful creation of bulk invitations.
        """
        mock_interview = MagicMock(interview_id="12345", title="Test Interview")
        mock_participant = MagicMock(participant_id="p123", email="test@example.com")
        mock_interview_get.return_value = mock_interview
        mock_participant_filter.return_value.first.return_value = mock_participant
        mock_invitation_filter.return_value.first.return_value = None

        participants_data = [{"email": "test@example.com", "profession": "Engineer"}]

        with patch.object(self.service, 'generate_invitation_token', return_value="test-token"), \
             patch('api.services.invitations.logic.current_app.email_service.send_batch_interview_invitations', return_value={"test@example.com": True}):
            result = self.service.create_bulk_invitations("12345", participants_data)

        self.assertIn("successful", result)
        self.assertIn("failed", result)
        self.assertEqual(len(result["successful"]), 1)
        self.assertEqual(result["successful"][0]["email"], "test@example.com")
        self.assertEqual(result["successful"][0]["token"], "test-token")
        mock_commit.assert_called_once()

    @patch('api.services.invitations.logic.db.session.rollback')
    def test_create_bulk_invitations_failure(self, mock_rollback):
        """
        Test failure during bulk invitation creation.
        """
        with patch('api.services.invitations.logic.Interview.query.get', return_value=None), \
             self.assertRaises(InvitationError) as context:
            self.service.create_bulk_invitations("12345", [{"email": "test@example.com"}])

        self.assertEqual(context.exception.code, "INTERVIEW_NOT_FOUND")
        mock_rollback.assert_called_once()

    @patch('api.services.invitations.logic.Invitation.query.filter_by')
    def test_verify_invitation_success(self, mock_filter_by):
        """
        Test successful verification of an invitation.
        """
        mock_invitation = MagicMock(
            invitation_token="test-token",
            expires_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        mock_filter_by.return_value.first.return_value = mock_invitation

        result = self.service.verify_invitation("test-token")
        self.assertEqual(result, mock_invitation)

    @patch('api.services.invitations.logic.Invitation.query.filter_by')
    def test_verify_invitation_expired(self, mock_filter_by):
        """
        Test verification failure for an expired invitation.
        """
        mock_invitation = MagicMock(
            invitation_token="test-token",
            expires_at=datetime.now(timezone.utc) - timedelta(days=1)
        )
        mock_filter_by.return_value.first.return_value = mock_invitation

        result = self.service.verify_invitation("test-token")
        self.assertIsNone(result)

    @patch('api.services.invitations.logic.Invitation.query.filter_by', return_value=None)
    def test_verify_invitation_invalid_token(self, mock_filter_by):
        """
        Test verification failure for an invalid invitation token.
        """
        result = self.service.verify_invitation("invalid-token")
        self.assertIsNone(result)

    @patch('api.services.invitations.logic.db.session.commit')
    @patch('api.services.invitations.logic.Invitation.query.filter_by')
    def test_revoke_invitation_success(self, mock_filter_by, mock_commit):
        """
        Test successful revocation of an invitation.
        """
        mock_invitation = MagicMock(invitation_token="test-token")
        mock_filter_by.return_value.first.return_value = mock_invitation

        result = self.service.revoke_invitation("test-token")
        self.assertTrue(result)
        mock_commit.assert_called_once()

    @patch('api.services.invitations.logic.db.session.rollback')
    def test_revoke_invitation_failure(self, mock_rollback):
        """
        Test failure during invitation revocation.
        """
        with patch('api.services.invitations.logic.Invitation.query.filter_by', side_effect=Exception("DB error")), \
             self.assertRaises(InvitationError) as context:
            self.service.revoke_invitation("test-token")

        self.assertEqual(context.exception.code, "INVITATION_REVOKE_ERROR")
        mock_rollback.assert_called_once()

    @patch('api.services.invitations.logic.Invitation.query.filter_by')
    def test_get_interview_invitations_success(self, mock_filter_by):
        """
        Test successful retrieval of invitations for an interview.
        """
        mock_invitation = MagicMock(participant_id="p123", interview_id="12345")
        mock_filter_by.return_value.all.return_value = [mock_invitation]

        result = self.service.get_interview_invitations("12345")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], mock_invitation)

    @patch('api.services.invitations.logic.Invitation.query.filter_by', side_effect=Exception("DB error"))
    def test_get_interview_invitations_failure(self, mock_filter_by):
        """
        Test failure during retrieval of invitations.
        """
        with self.assertRaises(InvitationError) as context:
            self.service.get_interview_invitations("12345")

        self.assertEqual(context.exception.code, "INVITATION_FETCH_ERROR")


if __name__ == "__main__":
    unittest.main()
