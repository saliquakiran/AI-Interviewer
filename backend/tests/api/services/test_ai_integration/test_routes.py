# backend/tests/api/services/test_ai_integration/test_routes.py
import unittest
from unittest.mock import patch, MagicMock
from flask import Flask, jsonify
from api.services.ai_integration.routes import ai_integration_bp, ai_service


class TestAIIntegrationRoutes(unittest.TestCase):
    def setUp(self):
        """
        Set up the Flask test client and application context.
        """
        self.app = Flask(__name__)
        self.app.register_blueprint(ai_integration_bp, url_prefix='/ai_integration')
        self.client = self.app.test_client()

    @patch('api.services.ai_integration.routes.login_required', return_value=lambda x: x)
    @patch('api.services.ai_integration.routes.ai_service.process_response')
    def test_process_interaction_success(self, mock_process_response, mock_login_required):
        """
        Test successful processing of an AI interaction.
        """
        mock_process_response.return_value = {
            'success': True,
            'response': {
                'text': "This is a follow-up question.",
                'timestamp': "2024-01-01T00:00:00Z"
            }
        }

        response = self.client.post(
            '/ai_integration/interview/123/interact',
            json={
                'question_text': "What is your opinion?",
                'response_text': "I think it's great."
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json['success'])
        self.assertEqual(response.json['response']['text'], "This is a follow-up question.")

    @patch('api.services.ai_integration.routes.login_required', return_value=lambda x: x)
    def test_process_interaction_missing_data(self, mock_login_required):
        """
        Test handling of a request with missing data.
        """
        response = self.client.post(
            '/ai_integration/interview/123/interact',
            json=None  # No data provided
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json['error'], 'No data provided')

    @patch('api.services.ai_integration.routes.login_required', return_value=lambda x: x)
    def test_process_interaction_missing_fields(self, mock_login_required):
        """
        Test handling of a request with missing required fields.
        """
        response = self.client.post(
            '/ai_integration/interview/123/interact',
            json={
                'question_text': "What is your opinion?"
                # Missing response_text
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json['error'], 'Missing required fields')
        self.assertEqual(response.json['code'], 'INVALID_REQUEST')

    @patch('api.services.ai_integration.routes.login_required', return_value=lambda x: x)
    @patch('api.services.ai_integration.routes.ai_service.process_response', side_effect=Exception("Processing error"))
    def test_process_interaction_server_error(self, mock_process_response, mock_login_required):
        """
        Test handling of a server-side error during interaction processing.
        """
        response = self.client.post(
            '/ai_integration/interview/123/interact',
            json={
                'question_text': "What is your opinion?",
                'response_text': "I think it's great."
            }
        )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Failed to process interaction')
        self.assertEqual(response.json['code'], 'INTERACTION_ERROR')

    @patch('api.services.ai_integration.routes.login_required', return_value=lambda x: x)
    @patch('api.services.ai_integration.routes.ai_service.process_response')
    def test_process_interaction_invalid_json(self, mock_process_response, mock_login_required):
        """
        Test handling of a request with invalid JSON data.
        """
        response = self.client.post(
            '/ai_integration/interview/123/interact',
            data="Invalid JSON",  # Invalid JSON data
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json['error'], 'No data provided')

    @patch('api.services.ai_integration.routes.login_required', return_value=lambda x: x)
    def test_process_interaction_invalid_method(self, mock_login_required):
        """
        Test handling of invalid HTTP methods for the route.
        """
        response = self.client.get('/ai_integration/interview/123/interact')  # GET method instead of POST
        self.assertEqual(response.status_code, 405)  # Method Not Allowed


if __name__ == "__main__":
    unittest.main()
