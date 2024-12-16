# backend/tests/test_run.py
import unittest
from unittest.mock import patch, MagicMock, call
from flask import Flask
from run import create_app, configure_websocket, initialize_database, socketio
from api.extensions import db, jwt, oauth
from config import Config


class TestRun(unittest.TestCase):
    @patch('run.Config', autospec=True)
    def test_create_app_success(self, mock_config):
        """
        Test that the create_app function initializes the app successfully.
        """
        mock_config.SECRET_KEY = "test-secret-key"
        app = create_app()

        self.assertIsInstance(app, Flask)
        self.assertEqual(app.config['SECRET_KEY'], "test-secret-key")
        self.assertTrue('/auth' in [rule.rule for rule in app.url_map.iter_rules()])

    @patch('run.Config.SECRET_KEY', None)
    def test_create_app_no_secret_key(self):
        """
        Test that create_app raises a ValueError when SECRET_KEY is not set.
        """
        with self.assertRaises(ValueError) as context:
            create_app()
        self.assertEqual(str(context.exception), "No SECRET_KEY set for Flask application")

    @patch('run.socketio.init_app')
    @patch('run.jwt.init_app')
    @patch('run.db.init_app')
    @patch('run.oauth.init_app')
    @patch('run.oauth.register')
    @patch('run.CORS')
    def test_create_app_extension_initialization(
        self, mock_cors, mock_oauth_register, mock_oauth_init, mock_db_init, mock_jwt_init, mock_socketio_init
    ):
        """
        Test that create_app initializes all extensions successfully.
        """
        app = create_app()

        # Ensure CORS is initialized
        mock_cors.assert_called_once_with(app, resources={r"/*": {"origins": "*"}})

        # Ensure database, JWT, and SocketIO are initialized
        mock_db_init.assert_called_once_with(app)
        mock_jwt_init.assert_called_once_with(app)
        mock_socketio_init.assert_called_once_with(app, message_queue='redis://')

        # Ensure OAuth is configured
        mock_oauth_init.assert_called_once_with(app)
        mock_oauth_register.assert_called_once_with(
            name='google',
            client_id=None,  # Default environment variables are not mocked here
            client_secret=None,
            server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
            client_kwargs={
                'scope': 'openid email profile',
                'prompt': 'select_account'
            }
        )

    @patch('run.EmailService')
    def test_create_app_email_service(self, mock_email_service):
        """
        Test that create_app initializes the email service correctly.
        """
        app = create_app()

        # Ensure email service is initialized
        mock_email_service.assert_called_once_with(app)
        self.assertIsNotNone(app.email_service)

    @patch('run.logger')
    @patch('run.socketio.on_error')
    @patch('run.socketio.on_error_default')
    @patch('run.socketio.on')
    def test_configure_websocket(self, mock_socketio_on, mock_socketio_error_default, mock_socketio_error, mock_logger):
        """
        Test that WebSocket error handlers and listeners are configured correctly.
        """
        app = MagicMock(spec=Flask)
        configure_websocket(app)

        # Assert that WebSocket handlers are registered
        mock_socketio_error.assert_called_once()
        mock_socketio_error_default.assert_called_once()

        # Assert that connect and disconnect listeners are registered
        mock_socketio_on.assert_any_call('connect')
        mock_socketio_on.assert_any_call('disconnect')

        # Assert that logs are generated for WebSocket events
        connect_call = call("Client connected to WebSocket")
        disconnect_call = call("Client disconnected from WebSocket")
        mock_logger.info.assert_has_calls([connect_call, disconnect_call], any_order=True)

    @patch('run.db.create_all')
    @patch('run.logger')
    def test_initialize_database_success(self, mock_logger, mock_create_all):
        """
        Test that initialize_database creates all tables successfully.
        """
        app = create_app()
        initialize_database(app)

        # Assert that database tables are created
        mock_create_all.assert_called_once()
        mock_logger.info.assert_called_once_with("Database tables created successfully!")

    @patch('run.db.create_all', side_effect=Exception("Database error"))
    @patch('run.logger')
    def test_initialize_database_failure(self, mock_logger, mock_create_all):
        """
        Test that initialize_database logs an error if table creation fails.
        """
        app = create_app()

        with self.assertRaises(Exception) as context:
            initialize_database(app)
        self.assertEqual(str(context.exception), "Database error")

        # Assert that the error is logged
        mock_logger.error.assert_called_once_with("Error creating database tables: Database error")

    @patch('run.socketio.run')
    @patch('run.initialize_database')
    @patch('run.logger')
    def test_main_startup_success(self, mock_logger, mock_initialize_database, mock_socketio_run):
        """
        Test that the application starts successfully and initializes all components.
        """
        with patch('run.app', create_app()):
            import run  # Re-import run to trigger __main__

        # Assert that initialize_database and socketio.run were called
        mock_initialize_database.assert_called_once()
        mock_socketio_run.assert_called_once()

        # Assert no errors were logged
        mock_logger.error.assert_not_called()

    @patch('run.socketio.run', side_effect=Exception("Startup error"))
    @patch('run.logger')
    def test_main_startup_failure(self, mock_logger, mock_socketio_run):
        """
        Test that the application logs an error if startup fails.
        """
        with patch('run.app', create_app()):
            with self.assertRaises(Exception) as context:
                import run  # Re-import run to trigger __main__

        self.assertEqual(str(context.exception), "Startup error")

        # Assert that the error is logged
        mock_logger.error.assert_called_once_with("Application startup error: Startup error")


if __name__ == "__main__":
    unittest.main()
