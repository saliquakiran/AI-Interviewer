# backend/tests/api/services/test_interview/test_routes.py
import unittest
from unittest.mock import patch, MagicMock
from flask import Flask, session, jsonify
from api.services.interviews.routes import interview_bp, interview_service


class TestInterviewRoutes(unittest.TestCase):
    def setUp(self):
        """
        Set up the Flask application and test client.
        """
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.config['SECRET_KEY'] = 'test-secret-key'
        self.app.register_blueprint(interview_bp, url_prefix='/interview')
        self.client = self.app.test_client()

    @patch('api.services.interviews.routes.login_required', return_value=lambda x: x)
    @patch('api.services.interviews.routes.interview_service.create_interview')
    def test_create_interview_success(self, mock_create_interview, mock_login_required):
        """
        Test successful creation of an interview.
        """
        mock_create_interview.return_value = MagicMock(interview_id="12345", title="Test Interview")
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/interview/create', json={
            "product_id": "product123",
            "title": "Test Interview",
            "description": "A test interview"
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['message'], 'Interview created successfully')

    @patch('api.services.interviews.routes.interview_service.create_interview', side_effect=Exception("Unexpected error"))
    def test_create_interview_failure(self, mock_create_interview):
        """
        Test failure during interview creation.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.post('/interview/create', json={
            "product_id": "product123",
            "title": "Test Interview"
        })

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.interviews.routes.login_required', return_value=lambda x: x)
    @patch('api.services.interviews.routes.interview_service.get_product_interviews')
    def test_get_product_interviews_success(self, mock_get_product_interviews, mock_login_required):
        """
        Test successful retrieval of product interviews.
        """
        mock_get_product_interviews.return_value = [
            MagicMock(interview_id="123", title="Interview 1"),
            MagicMock(interview_id="456", title="Interview 2")
        ]
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/interview/product/product123')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['interviews']), 2)

    @patch('api.services.interviews.routes.interview_service.get_product_interviews', side_effect=Exception("Unexpected error"))
    def test_get_product_interviews_failure(self, mock_get_product_interviews):
        """
        Test failure during retrieval of product interviews.
        """
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/interview/product/product123')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Internal server error')

    @patch('api.services.interviews.routes.interview_service.get_interview')
    def test_manage_interview_get_success(self, mock_get_interview):
        """
        Test successful retrieval of an interview.
        """
        mock_get_interview.return_value = MagicMock(interview_id="12345", title="Test Interview")
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.get('/interview/12345')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['title'], "Test Interview")

    @patch('api.services.interviews.routes.interview_service.update_interview')
    def test_manage_interview_put_success(self, mock_update_interview):
        """
        Test successful update of an interview.
        """
        mock_update_interview.return_value = MagicMock(interview_id="12345", title="Updated Interview")
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.put('/interview/12345', json={"title": "Updated Interview"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Interview updated successfully')

    @patch('api.services.interviews.routes.interview_service.delete_interview')
    def test_manage_interview_delete_success(self, mock_delete_interview):
        """
        Test successful deletion of an interview.
        """
        mock_delete_interview.return_value = True
        with self.client.session_transaction() as session:
            session['user_id'] = "user123"

        response = self.client.delete('/interview/12345')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Interview deleted successfully')

    @patch('api.services.interviews.routes.interview_service.get_interview_questions')
    def test_manage_interview_questions_get_success(self, mock_get_questions):
        """
        Test successful retrieval of interview questions.
        """
        mock_get_questions.return_value = [
            {"question_id": "1", "question": "What is your name?"},
            {"question_id": "2", "question": "How old are you?"}
        ]
        response = self.client.get('/interview/12345/questions')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json), 2)
        self.assertEqual(response.json[0]['question'], "What is your name?")

    @patch('api.services.interviews.routes.interview_service.add_question')
    def test_manage_interview_questions_post_success(self, mock_add_question):
        """
        Test successful addition of a new question to an interview.
        """
        mock_add_question.return_value = MagicMock(question_id="1", question="What is your name?")
        response = self.client.post('/interview/12345/questions', json={"question": "What is your name?"})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['message'], 'Question added successfully')

    @patch('api.services.interviews.routes.interview_service.save_response')
    def test_save_response_success(self, mock_save_response):
        """
        Test successful saving of a participant's response.
        """
        mock_save_response.return_value = True
        response = self.client.post('/interview/response', json={
            "participant_id": "participant123",
            "question_id": "question123",
            "response_text": "This is a response"
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['message'], 'Response saved successfully')


if __name__ == "__main__":
    unittest.main()
