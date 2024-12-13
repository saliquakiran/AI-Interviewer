# backend/tests/api/services/test_analytics/test_routes.py
import unittest
from unittest.mock import patch, MagicMock
from flask import Flask, jsonify
from api.services.analytics.routes import analytics_bp, analytics_service, interview_service


class TestAnalyticsRoutes(unittest.TestCase):
    def setUp(self):
        """
        Set up the Flask application and test client.
        """
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.register_blueprint(analytics_bp, url_prefix='/analytics')
        self.client = self.app.test_client()

    @patch('api.services.analytics.routes.login_required', return_value=lambda x: x)
    @patch('api.services.analytics.routes.interview_service.get_interview_questions')
    @patch('api.services.analytics.routes.interview_service.get_interview_responses')
    @patch('api.services.analytics.routes.analytics_service.analyze_interview_responses')
    def test_analyze_responses_success(
        self, mock_analyze_responses, mock_get_responses, mock_get_questions, mock_login_required
    ):
        """
        Test successful analysis of interview responses.
        """
        mock_get_questions.return_value = [
            {"question_id": "q1", "question": "What do you think?"},
            {"question_id": "q2", "question": "Why do you think that?"}
        ]
        mock_get_responses.return_value = {
            "q1": ["Response 1", "Response 2"],
            "q2": ["Response 3"]
        }
        mock_analyze_responses.return_value = {
            "key_themes": ["theme1", "theme2"],
            "sentiment": {"overall": {"score": 0.8, "explanation": "Positive sentiment"}},
            "summary": "This is a summary."
        }

        response = self.client.post('/analytics/analyze/12345')

        self.assertEqual(response.status_code, 200)
        self.assertIn("key_themes", response.json)
        self.assertEqual(response.json["key_themes"], ["theme1", "theme2"])
        self.assertIn("sentiment", response.json)
        self.assertEqual(response.json["sentiment"]["overall"]["score"], 0.8)

    @patch('api.services.analytics.routes.login_required', return_value=lambda x: x)
    @patch('api.services.analytics.routes.interview_service.get_interview_questions', side_effect=Exception("Interview questions not found"))
    def test_analyze_responses_missing_questions(self, mock_get_questions, mock_login_required):
        """
        Test analysis failure when interview questions cannot be retrieved.
        """
        response = self.client.post('/analytics/analyze/12345')

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Failed to analyze responses')
        self.assertEqual(response.json['code'], 'ANALYSIS_ERROR')

    @patch('api.services.analytics.routes.login_required', return_value=lambda x: x)
    @patch('api.services.analytics.routes.interview_service.get_interview_responses', side_effect=Exception("Interview responses not found"))
    def test_analyze_responses_missing_responses(self, mock_get_responses, mock_login_required):
        """
        Test analysis failure when interview responses cannot be retrieved.
        """
        response = self.client.post('/analytics/analyze/12345')

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json['error'], 'Failed to analyze responses')
        self.assertEqual(response.json['code'], 'ANALYSIS_ERROR')

    @patch('api.services.analytics.routes.login_required', return_value=lambda x: x)
    @patch('api.services.analytics.routes.interview_service.get_interview_questions')
    @patch('api.services.analytics.routes.interview_service.get_interview_responses')
    @patch('api.services.analytics.routes.analytics_service.analyze_interview_responses', side_effect=AnalyticsError("Analysis failed", "ANALYSIS_FAILURE"))
    def test_analyze_responses_analytics_error(
        self, mock_analyze_responses, mock_get_responses, mock_get_questions, mock_login_required
    ):
        """
        Test handling of an AnalyticsError during analysis.
        """
        mock_get_questions.return_value = [
            {"question_id": "q1", "question": "What do you think?"},
            {"question_id": "q2", "question": "Why do you think that?"}
        ]
        mock_get_responses.return_value = {
            "q1": ["Response 1", "Response 2"],
            "q2": ["Response 3"]
        }

        response = self.client.post('/analytics/analyze/12345')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json['error'], 'Analysis failed')
        self.assertEqual(response.json['code'], 'ANALYSIS_FAILURE')

    @patch('api.services.analytics.routes.login_required', return_value=lambda x: x)
    def test_analyze_responses_invalid_method(self, mock_login_required):
        """
        Test handling of an invalid HTTP method for the route.
        """
        response = self.client.get('/analytics/analyze/12345')  # GET method instead of POST
        self.assertEqual(response.status_code, 405)  # Method Not Allowed


if __name__ == "__main__":
    unittest.main()
