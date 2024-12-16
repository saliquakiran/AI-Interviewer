# backend/tests/api/models/test_responses/test_response.py
import unittest
from api.models.responses.response import Response
from api.models.interviews.question import Question
from api.models.interviews.participant import Participant
from api.extensions import db
from datetime import datetime, timezone, timedelta
import uuid


class TestResponseModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        # Create a test participant and question
        self.question = Question(
            question_id=str(uuid.uuid4()),
            interview_id=str(uuid.uuid4()),
            question="What is your opinion on remote work?"
        )
        self.participant = Participant(
            participant_id=str(uuid.uuid4()),
            email="participant@example.com",
            profession="Software Engineer",
            interview_id=self.question.interview_id
        )
        db.session.add(self.question)
        db.session.add(self.participant)
        db.session.commit()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_response(self):
        """
        Test creating a new response instance and saving it to the database.
        """
        response = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,
            response_text="I believe remote work increases productivity."
        )
        db.session.add(response)
        db.session.commit()

        saved_response = Response.query.first()

        self.assertIsNotNone(saved_response)
        self.assertEqual(saved_response.participant_id, self.participant.participant_id)
        self.assertEqual(saved_response.question_id, self.question.question_id)
        self.assertEqual(saved_response.response_text, "I believe remote work increases productivity.")
        self.assertIsNotNone(saved_response.completed_at)

    def test_null_participant_id(self):
        """
        Test that creating a Response without a participant_id raises an error.
        """
        with self.assertRaises(Exception):
            response = Response(
                participant_id=None,
                question_id=self.question.question_id,
                response_text="Missing participant ID."
            )
            db.session.add(response)
            db.session.commit()

    def test_null_question_id(self):
        """
        Test that creating a Response without a question_id raises an error.
        """
        with self.assertRaises(Exception):
            response = Response(
                participant_id=self.participant.participant_id,
                question_id=None,
                response_text="Missing question ID."
            )
            db.session.add(response)
            db.session.commit()

    def test_optional_response_text(self):
        """
        Test that the response_text field is optional when creating a Response.
        """
        response = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id
        )
        db.session.add(response)
        db.session.commit()

        saved_response = Response.query.first()
        self.assertIsNotNone(saved_response)
        self.assertIsNone(saved_response.response_text)

    def test_default_completed_at(self):
        """
        Test that completed_at is set to the current UTC time by default.
        """
        response = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,
            response_text="Default completed_at test."
        )
        db.session.add(response)
        db.session.commit()

        saved_response = Response.query.first()
        self.assertIsNotNone(saved_response.completed_at)
        self.assertAlmostEqual(
            saved_response.completed_at,
            datetime.now(timezone.utc),
            delta=timedelta(seconds=1)
        )

    def test_duplicate_participant_question_combination(self):
        """
        Test that creating multiple Responses with the same participant_id and question_id raises an error.
        """
        response1 = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,
            response_text="First response."
        )
        response2 = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,  # Same participant and question
            response_text="Duplicate response."
        )
        db.session.add(response1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(response2)
            db.session.commit()

    def test_cascade_delete_participant(self):
        """
        Test that deleting a Participant cascades to delete associated Responses.
        """
        response = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,
            response_text="Cascade delete participant test."
        )
        db.session.add(response)
        db.session.commit()

        db.session.delete(self.participant)
        db.session.commit()

        self.assertIsNone(Response.query.first())

    def test_cascade_delete_question(self):
        """
        Test that deleting a Question cascades to delete associated Responses.
        """
        response = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,
            response_text="Cascade delete question test."
        )
        db.session.add(response)
        db.session.commit()

        db.session.delete(self.question)
        db.session.commit()

        self.assertIsNone(Response.query.first())

    def test_response_with_large_text(self):
        """
        Test creating a Response with a large response_text field.
        """
        large_text = "This is a very large response text. " * 1000  # Repeated text
        response = Response(
            participant_id=self.participant.participant_id,
            question_id=self.question.question_id,
            response_text=large_text
        )
        db.session.add(response)
        db.session.commit()

        saved_response = Response.query.first()
        self.assertEqual(saved_response.response_text, large_text)


if __name__ == "__main__":
    unittest.main()
