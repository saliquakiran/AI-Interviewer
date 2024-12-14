# backend/tests/api/services/test_interview/test_logic.py
import unittest
from unittest.mock import patch, MagicMock
from api.services.interviews.logic import InterviewService, InterviewError
from api.models.interviews.interview import Interview
from api.models.interviews.question import Question
from api.models.interviews.participant import Participant
from api.models.responses.response import Response
from api.extensions import db
from datetime import datetime, timezone
import uuid


class TestInterviewService(unittest.TestCase):
    def setUp(self):
        """
        Set up the InterviewService instance and mocks.
        """
        self.service = InterviewService()

    @patch('api.services.interviews.logic.db.session.add')
    @patch('api.services.interviews.logic.db.session.commit')
    def test_create_interview_success(self, mock_commit, mock_add):
        """
        Test successful interview creation.
        """
        user_id = str(uuid.uuid4())
        interview_data = {
            "product_id": str(uuid.uuid4()),
            "title": "Test Interview",
            "description": "A test interview"
        }

        with patch.object(self.service.interview_schema, 'load', return_value=interview_data):
            interview = self.service.create_interview(user_id, interview_data)

        self.assertEqual(interview.creator, user_id)
        self.assertEqual(interview.title, "Test Interview")
        mock_add.assert_called_once()
        mock_commit.assert_called_once()

    @patch('api.services.interviews.logic.db.session.commit', side_effect=Exception("DB error"))
    def test_create_interview_failure(self, mock_commit):
        """
        Test failure during interview creation.
        """
        user_id = str(uuid.uuid4())
        interview_data = {"product_id": str(uuid.uuid4()), "title": "Test Interview"}

        with patch.object(self.service.interview_schema, 'load', return_value=interview_data), \
             self.assertRaises(InterviewError) as context:
            self.service.create_interview(user_id, interview_data)

        self.assertEqual(context.exception.code, "INTERVIEW_CREATE_ERROR")

    @patch('api.services.interviews.logic.db.session.add')
    @patch('api.services.interviews.logic.db.session.commit')
    def test_add_question_success(self, mock_commit, mock_add):
        """
        Test successful question addition to an interview.
        """
        interview_id = str(uuid.uuid4())
        question_data = {"question": "What is your favorite color?"}

        with patch.object(self.service.question_schema, 'load', return_value=question_data):
            question = self.service.add_question(interview_id, question_data)

        self.assertEqual(question.interview_id, interview_id)
        self.assertEqual(question.question, "What is your favorite color?")
        mock_add.assert_called_once()
        mock_commit.assert_called_once()

    @patch('api.services.interviews.logic.db.session.commit', side_effect=Exception("DB error"))
    def test_add_question_failure(self, mock_commit):
        """
        Test failure during question addition.
        """
        interview_id = str(uuid.uuid4())
        question_data = {"question": "What is your favorite color?"}

        with patch.object(self.service.question_schema, 'load', return_value=question_data), \
             self.assertRaises(InterviewError) as context:
            self.service.add_question(interview_id, question_data)

        self.assertEqual(context.exception.code, "QUESTION_CREATE_ERROR")

    @patch('api.services.interviews.logic.Interview.query.filter_by')
    def test_get_interview_success(self, mock_filter_by):
        """
        Test successful retrieval of an interview.
        """
        mock_interview = MagicMock(interview_id="12345", creator="user_id")
        mock_filter_by.return_value.first.return_value = mock_interview

        interview = self.service.get_interview("12345", "user_id")
        self.assertEqual(interview, mock_interview)

    @patch('api.services.interviews.logic.Interview.query.filter_by', return_value=None)
    def test_get_interview_failure(self, mock_filter_by):
        """
        Test failure during interview retrieval.
        """
        with self.assertRaises(InterviewError) as context:
            self.service.get_interview("12345", "user_id")
        self.assertEqual(context.exception.code, "INTERVIEW_NOT_FOUND")

    @patch('api.services.interviews.logic.Question.query.filter_by')
    def test_get_interview_questions_success(self, mock_filter_by):
        """
        Test successful retrieval of questions for an interview.
        """
        mock_question = MagicMock(question_id="1", question="What is your name?")
        mock_filter_by.return_value.order_by.return_value.all.return_value = [mock_question]

        questions = self.service.get_interview_questions("12345")
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]['question'], "What is your name?")

    @patch('api.services.interviews.logic.db.session.query')
    @patch('api.services.interviews.logic.Question.query.filter_by')
    def test_get_interview_responses_success(self, mock_question_filter, mock_session_query):
        """
        Test successful retrieval of responses grouped by question.
        """
        mock_question = MagicMock(question_id="1", question="What is your favorite color?")
        mock_response = MagicMock(
            Response=MagicMock(response_text="Blue", completed_at=datetime.now(timezone.utc)),
            Participant=MagicMock(email="test@example.com")
        )

        mock_question_filter.return_value.all.return_value = [mock_question]
        mock_session_query.return_value.filter.return_value.all.return_value = [mock_response]

        responses = self.service.get_interview_responses("12345")
        self.assertIn("1", responses)
        self.assertEqual(len(responses["1"]), 1)
        self.assertEqual(responses["1"][0]["response_text"], "Blue")

    @patch('api.services.interviews.logic.db.session.commit', side_effect=Exception("DB error"))
    def test_delete_interview_failure(self, mock_commit):
        """
        Test failure during interview deletion.
        """
        interview_id = str(uuid.uuid4())
        user_id = str(uuid.uuid4())

        with patch.object(self.service, 'get_interview', return_value=MagicMock()), \
             self.assertRaises(InterviewError) as context:
            self.service.delete_interview(interview_id, user_id)

        self.assertEqual(context.exception.code, "INTERVIEW_DELETE_ERROR")


if __name__ == "__main__":
    unittest.main()
