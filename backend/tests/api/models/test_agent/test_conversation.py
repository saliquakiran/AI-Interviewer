# backend/tests/api/models/test_agent/test_conversation.py
import unittest
from datetime import datetime
from api.models.agent.conversation import Conversation
from api.extensions import db
import uuid


class TestConversationModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and session.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        """
        Tear down the test database and session.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_create_conversation(self):
        """
        Test creating a new conversation instance and saving it to the database.
        """
        conversation = Conversation(
            interview_id=str(uuid.uuid4()),
            user_input="User's first input.",
            agent_response="Agent's response.",
            is_follow_up=False,
            follow_up_sequence=0
        )
        db.session.add(conversation)
        db.session.commit()

        saved_conversation = Conversation.query.first()

        self.assertIsNotNone(saved_conversation)
        self.assertEqual(saved_conversation.user_input, "User's first input.")
        self.assertEqual(saved_conversation.agent_response, "Agent's response.")
        self.assertFalse(saved_conversation.is_follow_up)
        self.assertEqual(saved_conversation.follow_up_sequence, 0)

    def test_to_dict(self):
        """
        Test the to_dict method of the Conversation model.
        """
        conversation = Conversation(
            interview_id=str(uuid.uuid4()),
            user_input="User's input for dictionary test.",
            agent_response="Agent's response for dictionary test.",
            is_follow_up=True,
            follow_up_sequence=1
        )
        db.session.add(conversation)
        db.session.commit()

        conversation_dict = conversation.to_dict()

        self.assertEqual(conversation_dict['user_input'], "User's input for dictionary test.")
        self.assertEqual(conversation_dict['agent_response'], "Agent's response for dictionary test.")
        self.assertTrue(conversation_dict['is_follow_up'])
        self.assertEqual(conversation_dict['follow_up_sequence'], 1)
        self.assertIn('conversation_id', conversation_dict)
        self.assertIn('created_at', conversation_dict)

    def test_default_values(self):
        """
        Test that default values are correctly applied when creating a Conversation instance.
        """
        conversation = Conversation(
            interview_id=str(uuid.uuid4()),
            user_input="User's input.",
            agent_response="Agent's response."
        )
        db.session.add(conversation)
        db.session.commit()

        saved_conversation = Conversation.query.first()

        self.assertFalse(saved_conversation.is_follow_up)
        self.assertEqual(saved_conversation.follow_up_sequence, 0)
        self.assertIsNotNone(saved_conversation.created_at)

    def test_null_interview_id(self):
        """
        Test that creating a Conversation without an interview_id raises an error.
        """
        with self.assertRaises(Exception):
            conversation = Conversation(
                user_input="User input without interview ID.",
                agent_response="Agent response without interview ID."
            )
            db.session.add(conversation)
            db.session.commit()

    def test_empty_user_input(self):
        """
        Test that creating a Conversation with empty user_input raises an error.
        """
        with self.assertRaises(Exception):
            conversation = Conversation(
                interview_id=str(uuid.uuid4()),
                user_input="",
                agent_response="Agent's response."
            )
            db.session.add(conversation)
            db.session.commit()

    def test_empty_agent_response(self):
        """
        Test that creating a Conversation with empty agent_response raises an error.
        """
        with self.assertRaises(Exception):
            conversation = Conversation(
                interview_id=str(uuid.uuid4()),
                user_input="User's input.",
                agent_response=""
            )
            db.session.add(conversation)
            db.session.commit()

    def test_cascade_delete(self):
        """
        Test that deleting an Interview cascades to delete associated Conversations.
        """
        # Assume an Interview model exists and is properly defined
        from api.models.interview import Interview

        interview = Interview(interview_id=str(uuid.uuid4()), title="Test Interview")
        db.session.add(interview)
        db.session.commit()

        conversation = Conversation(
            interview_id=interview.interview_id,
            user_input="User's input.",
            agent_response="Agent's response."
        )
        db.session.add(conversation)
        db.session.commit()

        db.session.delete(interview)
        db.session.commit()

        # Ensure the conversation is deleted when the interview is deleted
        self.assertIsNone(Conversation.query.first())

    def test_invalid_follow_up_sequence(self):
        """
        Test that creating a Conversation with a negative follow_up_sequence raises an error.
        """
        with self.assertRaises(Exception):
            conversation = Conversation(
                interview_id=str(uuid.uuid4()),
                user_input="User's input.",
                agent_response="Agent's response.",
                follow_up_sequence=-1
            )
            db.session.add(conversation)
            db.session.commit()


if __name__ == "__main__":
    unittest.main()
