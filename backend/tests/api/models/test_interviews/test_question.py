# backend/tests/api/models/test_interviews/test_question.py
import unittest
from api.models.interviews.question import Question
from api.models.interviews.interview import Interview
from api.extensions import db
from datetime import datetime, timedelta
import uuid


class TestQuestionModel(unittest.TestCase):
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

    def test_create_question(self):
        """
        Test creating a new question instance and saving it to the database.
        """
        question = Question(
            question_id=str(uuid.uuid4()),
            interview_id=self.interview.interview_id,
            question="What is your favorite programming language?"
        )
        db.session.add(question)
        db.session.commit()

        saved_question = Question.query.first()

        self.assertIsNotNone(saved_question)
        self.assertEqual(saved_question.interview_id, self.interview.interview_id)
        self.assertEqual(saved_question.question, "What is your favorite programming language?")
        self.assertIsNotNone(saved_question.created_at)

    def test_null_interview_id(self):
        """
        Test that creating a Question without an interview_id raises an error.
        """
        with self.assertRaises(Exception):
            question = Question(
                question_id=str(uuid.uuid4()),
                interview_id=None,
                question="Question without interview_id"
            )
            db.session.add(question)
            db.session.commit()

    def test_null_question_text(self):
        """
        Test that creating a Question without a question text raises an error.
        """
        with self.assertRaises(Exception):
            question = Question(
                question_id=str(uuid.uuid4()),
                interview_id=self.interview.interview_id,
                question=None
            )
            db.session.add(question)
            db.session.commit()

    def test_empty_question_text(self):
        """
        Test that creating a Question with an empty question text raises an error.
        """
        with self.assertRaises(Exception):
            question = Question(
                question_id=str(uuid.uuid4()),
                interview_id=self.interview.interview_id,
                question=""
            )
            db.session.add(question)
            db.session.commit()

    def test_default_created_at(self):
        """
        Test that created_at is set to the current UTC time by default.
        """
        question = Question(
            question_id=str(uuid.uuid4()),
            interview_id=self.interview.interview_id,
            question="What is your preferred development environment?"
        )
        db.session.add(question)
        db.session.commit()

        saved_question = Question.query.first()
        self.assertIsNotNone(saved_question.created_at)
        self.assertAlmostEqual(
            saved_question.created_at,
            datetime.utcnow(),
            delta=timedelta(seconds=1)
        )

    def test_relationship_with_interview(self):
        """
        Test the relationship between Question and Interview models.
        """
        question = Question(
            question_id=str(uuid.uuid4()),
            interview_id=self.interview.interview_id,
            question="How do you approach debugging complex issues?"
        )
        db.session.add(question)
        db.session.commit()

        saved_question = Question.query.first()
        self.assertEqual(saved_question.interview_id, self.interview.interview_id)

    def test_cascade_delete_interview(self):
        """
        Test that deleting an Interview cascades to delete associated Questions.
        """
        question = Question(
            question_id=str(uuid.uuid4()),
            interview_id=self.interview.interview_id,
            question="What is your preferred database?"
        )
        db.session.add(question)
        db.session.commit()

        db.session.delete(self.interview)
        db.session.commit()

        # Ensure the question is deleted when the interview is deleted
        self.assertIsNone(Question.query.first())

    def test_duplicate_question_ids(self):
        """
        Test that creating multiple Questions with the same question_id raises an error.
        """
        question_id = str(uuid.uuid4())
        question1 = Question(
            question_id=question_id,
            interview_id=self.interview.interview_id,
            question="Question 1"
        )
        question2 = Question(
            question_id=question_id,  # Duplicate ID
            interview_id=self.interview.interview_id,
            question="Question 2"
        )
        db.session.add(question1)
        db.session.commit()

        with self.assertRaises(Exception):
            db.session.add(question2)
            db.session.commit()


if __name__ == "__main__":
    unittest.main()
