# backend/tests/api/models/test_invitations/test_invitation.py
import unittest
from api.models.invitations.invitation import Invitation
from api.models.interviews.participant import Participant
from api.models.interviews.interview import Interview
from api.extensions import db
from datetime import datetime, timedelta, timezone
import uuid


class TestInvitationModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        # Create a test interview and participant
        self.interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=str(uuid.uuid4()),  # Mock creator ID
            product_id=str(uuid.uuid4()),  # Mock product ID
            title="Test Interview"
        )
        self.participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="participant@example.com",
            profession="Software Engineer",
            interview_id=self.interview.interview_id
        )
        db.session.add(self.interview)
        db.session.add(self.participant)
        db.session.commit()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_invitation(self):
        """
        Test creating a new invitation instance and saving it to the database.
        """
        invitation = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,
            invitation_token="test-token",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        db.session.add(invitation)
        db.session.commit()

        saved_invitation = Invitation.query.first()

        self.assertIsNotNone(saved_invitation)
        self.assertEqual(saved_invitation.participant_id, self.participant.participant_id)
        self.assertEqual(saved_invitation.interview_id, self.interview.interview_id)
        self.assertEqual(saved_invitation.invitation_token, "test-token")
        self.assertIsNotNone(saved_invitation.created_at)
        self.assertGreater(saved_invitation.expires_at, saved_invitation.created_at)

    def test_null_participant_id(self):
        """
        Test that creating an Invitation without a participant_id raises an error.
        """
        with self.assertRaises(Exception):
            invitation = Invitation(
                participant_id=None,
                interview_id=self.interview.interview_id,
                invitation_token="test-token",
                expires_at=datetime.now(timezone.utc) + timedelta(days=7)
            )
            db.session.add(invitation)
            db.session.commit()

    def test_null_interview_id(self):
        """
        Test that creating an Invitation without an interview_id raises an error.
        """
        with self.assertRaises(Exception):
            invitation = Invitation(
                participant_id=self.participant.participant_id,
                interview_id=None,
                invitation_token="test-token",
                expires_at=datetime.now(timezone.utc) + timedelta(days=7)
            )
            db.session.add(invitation)
            db.session.commit()

    def test_null_invitation_token(self):
        """
        Test that creating an Invitation without an invitation_token raises an error.
        """
        with self.assertRaises(Exception):
            invitation = Invitation(
                participant_id=self.participant.participant_id,
                interview_id=self.interview.interview_id,
                invitation_token=None,
                expires_at=datetime.now(timezone.utc) + timedelta(days=7)
            )
            db.session.add(invitation)
            db.session.commit()

    def test_null_expires_at(self):
        """
        Test that creating an Invitation without an expires_at field raises an error.
        """
        with self.assertRaises(Exception):
            invitation = Invitation(
                participant_id=self.participant.participant_id,
                interview_id=self.interview.interview_id,
                invitation_token="test-token",
                expires_at=None
            )
            db.session.add(invitation)
            db.session.commit()

    def test_unique_participant_interview_combination(self):
        """
        Test that creating multiple Invitations with the same participant_id and interview_id raises an error.
        """
        invitation1 = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,
            invitation_token="token-1",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        invitation2 = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,  # Same participant and interview
            invitation_token="token-2",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        db.session.add(invitation1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(invitation2)
            db.session.commit()

    def test_cascade_delete_participant(self):
        """
        Test that deleting a Participant cascades to delete associated Invitations.
        """
        invitation = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,
            invitation_token="cascade-test",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        db.session.add(invitation)
        db.session.commit()

        db.session.delete(self.participant)
        db.session.commit()

        self.assertIsNone(Invitation.query.first())

    def test_cascade_delete_interview(self):
        """
        Test that deleting an Interview cascades to delete associated Invitations.
        """
        invitation = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,
            invitation_token="cascade-test",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        db.session.add(invitation)
        db.session.commit()

        db.session.delete(self.interview)
        db.session.commit()

        self.assertIsNone(Invitation.query.first())

    def test_expired_invitation(self):
        """
        Test that an Invitation with an expired date is identified correctly.
        """
        expired_invitation = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,
            invitation_token="expired-token",
            expires_at=datetime.now(timezone.utc) - timedelta(days=1)  # Already expired
        )
        db.session.add(expired_invitation)
        db.session.commit()

        saved_invitation = Invitation.query.first()
        self.assertTrue(saved_invitation.expires_at < datetime.now(timezone.utc))

    def test_valid_invitation(self):
        """
        Test that an Invitation with a future expiry date is valid.
        """
        valid_invitation = Invitation(
            participant_id=self.participant.participant_id,
            interview_id=self.interview.interview_id,
            invitation_token="valid-token",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        db.session.add(valid_invitation)
        db.session.commit()

        saved_invitation = Invitation.query.first()
        self.assertTrue(saved_invitation.expires_at > datetime.now(timezone.utc))


if __name__ == "__main__":
    unittest.main()
