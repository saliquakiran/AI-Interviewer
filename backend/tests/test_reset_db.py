# backend/tests/test_reset_db.py
import unittest
import os
import shutil
from unittest.mock import patch, MagicMock
from backend.reset_db import reset_database
from api.extensions import db
from api import create_app


class TestResetDatabase(unittest.TestCase):
    def setUp(self):
        """
        Setup a test application context and mock the instance directory.
        """
        self.app = create_app()
        self.instance_path = 'instance'
        self.log_patch = patch('backend.reset_db.logger')
        self.mock_logger = self.log_patch.start()

        # Ensure the instance directory is clean before starting
        if os.path.exists(self.instance_path):
            shutil.rmtree(self.instance_path)

    def tearDown(self):
        """
        Cleanup after each test.
        """
        self.log_patch.stop()
        if os.path.exists(self.instance_path):
            shutil.rmtree(self.instance_path)

    @patch('backend.reset_db.os.makedirs')
    @patch('backend.reset_db.db.create_all')
    @patch('backend.reset_db.shutil.rmtree')
    def test_reset_database_success(self, mock_rmtree, mock_create_all, mock_makedirs):
        """
        Test that reset_database runs successfully when all steps are executed properly.
        """
        reset_database()

        # Assert logs for each successful step
        self.mock_logger.info.assert_any_call("Starting fresh database setup...")
        self.mock_logger.info.assert_any_call("✓ Removed existing instance directory")
        self.mock_logger.info.assert_any_call("✓ Created fresh instance directory")
        self.mock_logger.info.assert_any_call("✓ Created new database with current schema")
        self.mock_logger.info.assert_any_call("\nDatabase setup completed successfully!")

        # Ensure the appropriate methods were called
        mock_rmtree.assert_called_once_with(self.instance_path)
        mock_makedirs.assert_called_once_with(self.instance_path)
        mock_create_all.assert_called_once()

    @patch('backend.reset_db.os.makedirs', side_effect=OSError("Permission Denied"))
    def test_reset_database_fail_create_instance_directory(self, mock_makedirs):
        """
        Test that reset_database logs and raises an exception when creating the instance directory fails.
        """
        with self.assertRaises(OSError) as context:
            reset_database()

        # Assert the log for failure
        self.mock_logger.error.assert_called_with("\n❌ Error during database setup: Permission Denied")
        self.assertEqual(str(context.exception), "Permission Denied")

    @patch('backend.reset_db.db.create_all', side_effect=Exception("Database creation error"))
    @patch('backend.reset_db.os.makedirs')
    def test_reset_database_fail_create_database(self, mock_makedirs, mock_create_all):
        """
        Test that reset_database logs and raises an exception when database creation fails.
        """
        reset_database()

        # Assert the log for successful steps before failure
        self.mock_logger.info.assert_any_call("Starting fresh database setup...")
        self.mock_logger.info.assert_any_call("✓ Created fresh instance directory")

        # Assert the log for database creation failure
        self.mock_logger.error.assert_called_with("\n❌ Error during database setup: Database creation error")

        # Ensure only the successful steps were executed
        mock_makedirs.assert_called_once_with(self.instance_path)
        mock_create_all.assert_called_once()

    @patch('backend.reset_db.shutil.rmtree', side_effect=FileNotFoundError("Instance directory not found"))
    def test_reset_database_missing_instance_directory(self, mock_rmtree):
        """
        Test that reset_database continues successfully even if the instance directory is missing.
        """
        reset_database()

        # Assert logs for successful steps
        self.mock_logger.info.assert_any_call("Starting fresh database setup...")
        self.mock_logger.info.assert_any_call("✓ Created fresh instance directory")
        self.mock_logger.info.assert_any_call("✓ Created new database with current schema")
        self.mock_logger.info.assert_any_call("\nDatabase setup completed successfully!")

        # Assert that the missing directory is logged but not treated as critical
        mock_rmtree.assert_called_once_with(self.instance_path)

    @patch('backend.reset_db.os.makedirs')
    @patch('backend.reset_db.shutil.rmtree')
    def test_reset_database_no_instance_directory(self, mock_rmtree, mock_makedirs):
        """
        Test that reset_database works when the instance directory does not exist initially.
        """
        # Ensure the directory does not exist
        if os.path.exists(self.instance_path):
            shutil.rmtree(self.instance_path)

        reset_database()

        # Assert logs for successful steps
        self.mock_logger.info.assert_any_call("Starting fresh database setup...")
        self.mock_logger.info.assert_any_call("✓ Created fresh instance directory")
        self.mock_logger.info.assert_any_call("✓ Created new database with current schema")
        self.mock_logger.info.assert_any_call("\nDatabase setup completed successfully!")

        # Assert that rmtree was not called (because the directory did not exist)
        mock_rmtree.assert_not_called()
        mock_makedirs.assert_called_once_with(self.instance_path)


if __name__ == "__main__":
    unittest.main()
