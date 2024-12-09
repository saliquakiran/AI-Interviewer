# backend/tests/api/models/test_interviews/test_participant.py
import unittest
from api.models.interviews.participant import Participant
from api.models.interviews.interview import Interview
from api.extensions import db
from datetime import datetime, timezone
import uuid


class TestParticipantModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        # Create a test interview
        self.interview = Interview(
            interview_id=str(uuid.uuid4()),
            creator=str(uuid.uuid4()),  # Mock creator ID
            product_id=str(uuid.uuid4()),  # Mock product ID
            title="Test Interview"
        )
        db.session.add(self.interview)
        db.session.commit()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_participant(self):
        """
        Test creating a new participant instance and saving it to the database.
        """
        participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="testparticipant@example.com",
            profession="Software Engineer",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant)
        db.session.commit()

        saved_participant = Participant.query.first()

        self.assertIsNotNone(saved_participant)
        self.assertEqual(saved_participant.email, "testparticipant@example.com")
        self.assertEqual(saved_participant.profession, "Software Engineer")
        self.assertEqual(saved_participant.interview_id, self.interview.interview_id)
        self.assertIsNotNone(saved_participant.created_at)

    def test_unique_email(self):
        """
        Test that creating multiple participants with the same email raises an error.
        """
        participant1 = Participant(
            participant_id=str(uuid.uuid4()),
            email="uniqueemail@example.com",
            profession="Engineer",
            interview_id=self.interview.interview_id
        )
        participant2 = Participant(
            participant_id=str(uuid.uuid4()),
            email="uniqueemail@example.com",  # Duplicate email
            profession="Designer",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(participant2)
            db.session.commit()

    def test_null_email(self):
        """
        Test that creating a Participant without an email raises an error.
        """
        with self.assertRaises(Exception):
            participant = Participant(
                participant_id=str(uuid.uuid4()),
                email=None,
                profession="Test Profession",
                interview_id=self.interview.interview_id
            )
            db.session.add(participant)
            db.session.commit()

    def test_null_participant_id(self):
        """
        Test that creating a Participant without a participant_id raises an error.
        """
        with self.assertRaises(Exception):
            participant = Participant(
                participant_id=None,
                email="testparticipant@example.com",
                profession="Test Profession",
                interview_id=self.interview.interview_id
            )
            db.session.add(participant)
            db.session.commit()

    def test_optional_profession(self):
        """
        Test that the profession field is optional when creating a Participant.
        """
        participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="optionalprofession@example.com",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant)
        db.session.commit()

        saved_participant = Participant.query.first()
        self.assertIsNotNone(saved_participant)
        self.assertEqual(saved_participant.profession, None)

    def test_relationship_with_interview(self):
        """
        Test the relationship between Participant and Interview models.
        """
        participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="relationship@example.com",
            profession="Engineer",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant)
        db.session.commit()

        saved_participant = Participant.query.first()
        self.assertEqual(saved_participant.interview_id, self.interview.interview_id)

    def test_cascade_delete_interview(self):
        """
        Test that deleting an Interview cascades to delete associated Participants.
        """
        participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="cascade@example.com",
            profession="Engineer",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant)
        db.session.commit()

        db.session.delete(self.interview)
        db.session.commit()

        # Ensure the participant is deleted when the interview is deleted
        self.assertIsNone(Participant.query.first())

    def test_invalid_email_format(self):
        """
        Test that creating a Participant with an invalid email format raises an error.
        """
        with self.assertRaises(Exception):
            participant = Participant(
                participant_id=str(uuid.uuid4()),
                email="invalid-email-format",  # Invalid email
                profession="Engineer",
                interview_id=self.interview.interview_id
            )
            db.session.add(participant)
            db.session.commit()

    def test_default_created_at(self):
        """
        Test that created_at is set to the current UTC time by default.
        """
        participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="defaultcreated@example.com",
            profession="Engineer",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant)
        db.session.commit()

        saved_participant = Participant.query.first()
        self.assertIsNotNone(saved_participant.created_at)
        self.assertAlmostEqual(
            saved_participant.created_at,
            datetime.now(timezone.utc),
            delta=timedelta(seconds=1)
        )

    def test_duplicate_participant_ids(self):
        """
        Test that creating multiple Participants with the same participant_id raises an error.
        """
        participant_id = str(uuid.uuid4())
        participant1 = Participant(
            participant_id=participant_id,
            email="participant1@example.com",
            profession="Engineer",
            interview_id=self.interview.interview_id
        )
        participant2 = Participant(
            participant_id=participant_id,  # Duplicate ID
            email="participant2@example.com",
            profession="Designer",
            interview_id=self.interview.interview_id
        )
        db.session.add(participant1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(participant2)
            db.session.commit()


if __name__ == "__main__":
    unittest.main()
