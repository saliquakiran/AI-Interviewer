# backend/tests/api/services/test_invitation/test_routes.py
import unittest
from unittest.mock import patch, MagicMock
from flask import Flask, session, jsonify
from api.services.invitations.routes import invitation_bp, invitation_service, interview_service


class TestInvitationRoutes(unittest.TestCase):
    def setUp(self):
        """
        Set up the Flask application and test client.
        """
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.config['SECRET_KEY'] = 'test-secret-key'
        self.app.register_blueprint(invitation_bp, url_prefix='/invitation')
        self.client = self.app.test_client()

    @patch('api.services.invitations.routes.login_required', return_value=lambda x: x)
    @patch('api.services.invitations.routes.invitation_service.create_bulk_invitations')
    def test_create_bulk_invitations_success(self, mock_create_bulk_invitations, mock_login_required):
        """
        Test successful creation of bulk invitations.
        """
        mock_create_bulk_invitations.return_value = {
            'successful': [{"email": "test@example.com", "token": "test-token"}],
            'failed': []
        }
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/invitation/bulk/interview123', json={
            "participants": [{"email": "test@example.com", "profession": "Engineer"}]
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['message'], 'Invitations processed successfully')
        self.assertEqual(response.json['results']['successful'], 1)
        self.assertEqual(response.json['results']['failed'], 0)

    @patch('api.services.invitations.routes.invitation_service.create_bulk_invitations', side_effect=Exception("Unexpected error"))
    def test_create_bulk_invitations_failure(self, mock_create_bulk_invitations):
        """
        Test failure during bulk invitation creation.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/invitation/bulk/interview123', json={
            "participants": [{"email": "test@example.com", "profession": "Engineer"}]
        })

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Failed to process invitations')

    @patch('api.services.invitations.routes.invitation_service.get_interview_invitations')
    def test_get_invitations_success(self, mock_get_invitations):
        """
        Test successful retrieval of invitations for an interview.
        """
        mock_get_invitations.return_value = [
            MagicMock(invitation_token="test-token", participant_email="test@example.com")
        ]
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/invitation/interview123')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['invitations']), 1)

    @patch('api.services.invitations.routes.invitation_service.get_interview_invitations', side_effect=Exception("Unexpected error"))
    def test_get_invitations_failure(self, mock_get_invitations):
        """
        Test failure during retrieval of invitations.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/invitation/interview123')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.invitations.routes.invitation_service.verify_invitation')
    def test_verify_invitation_success(self, mock_verify_invitation):
        """
        Test successful verification of an invitation.
        """
        mock_verify_invitation.return_value = MagicMock(invitation_token="test-token")
        response = self.client.get('/invitation/verify/test-token')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json['valid'])
        self.assertEqual(response.json['invitation']['invitation_token'], "test-token")

    @patch('api.services.invitations.routes.invitation_service.verify_invitation', side_effect=Exception("Verification failed"))
    def test_verify_invitation_failure(self, mock_verify_invitation):
        """
        Test failure during invitation verification.
        """
        response = self.client.get('/invitation/verify/test-token')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.invitations.routes.invitation_service.revoke_invitation')
    def test_revoke_invitation_success(self, mock_revoke_invitation):
        """
        Test successful revocation of an invitation.
        """
        mock_revoke_invitation.return_value = True
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.delete('/invitation/revoke/test-token')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Invitation revoked successfully')

    @patch('api.services.invitations.routes.invitation_service.revoke_invitation', side_effect=Exception("Revocation failed"))
    def test_revoke_invitation_failure(self, mock_revoke_invitation):
        """
        Test failure during invitation revocation.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.delete('/invitation/revoke/test-token')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.invitations.routes.invitation_service.get_interview_invitations')
    @patch('api.services.invitations.routes.interview_service.get_interview')
    def test_manage_participants_success(self, mock_get_interview, mock_get_invitations):
        """
        Test successful management of participants.
        """
        mock_get_interview.return_value = MagicMock(interview_id="12345")
        mock_get_invitations.return_value = [
            MagicMock(participant_id="p123", email="test@example.com")
        ]
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/invitation/manage/interview123')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Participants', response.data)

    @patch('api.services.invitations.routes.interview_service.get_interview', side_effect=Exception("Interview not found"))
    def test_manage_participants_failure(self, mock_get_interview):
        """
        Test failure during management of participants.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/invitation/manage/interview123')
        self.assertEqual(response.status_code, 302)  # Redirect due to failure


if __name__ == "__main__":
    unittest.main()
