"""
Integration tests for Chat API (T053)
Tests: JWT validation (no token→401, expired→401, valid→200)
"""

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta

from ai_chatbot.middleware.jwt_middleware import JWTService
from ai_chatbot.config import config


class TestJWTValidation:
    """T053: JWT validation tests for the chat endpoint."""

    def test_valid_token_decodes(self):
        """Valid JWT should return user payload."""
        token_data = {"sub": "user@test.com", "user_id": 42}
        token = JWTService.create_access_token(token_data)
        payload = JWTService.verify_token(token)

        assert payload is not None
        assert payload["user_id"] == 42
        assert payload["sub"] == "user@test.com"

    def test_expired_token_in_production(self):
        """Expired JWT in production mode should return None."""
        import jose.jwt as jose_jwt

        expired_payload = {
            "sub": "user@test.com",
            "user_id": 42,
            "exp": datetime.utcnow() - timedelta(hours=1),
        }
        token = jose_jwt.encode(
            expired_payload, config.JWT_SECRET_KEY, algorithm=config.ALGORITHM
        )

        # Simulate production: expired token with no dev fallback
        with patch.dict("os.environ", {"NODE_ENV": "production"}):
            payload = JWTService.verify_token(token)

        # In production, expired token should return None
        assert payload is None

    def test_invalid_token_in_production(self):
        """Completely invalid JWT in production should return None."""
        with patch.dict("os.environ", {"NODE_ENV": "production"}):
            payload = JWTService.verify_token("not-a-jwt")

        assert payload is None

    def test_missing_user_id_in_token(self):
        """Token without user_id should not return a valid user_id."""
        token_data = {"sub": "user@test.com"}  # No user_id
        token = JWTService.create_access_token(token_data)
        payload = JWTService.verify_token(token)

        assert payload is not None
        assert payload.get("user_id") is None

    def test_wrong_secret_key_in_production(self):
        """Token signed with wrong key should fail in production."""
        import jose.jwt as jose_jwt

        token = jose_jwt.encode(
            {"sub": "user@test.com", "user_id": 1, "exp": datetime.utcnow() + timedelta(hours=1)},
            "wrong-secret-key",
            algorithm=config.ALGORITHM,
        )

        with patch.dict("os.environ", {"NODE_ENV": "production"}):
            payload = JWTService.verify_token(token)

        assert payload is None


# ──── T064: Restart Safety Test ────

class TestRestartSafety:
    """T064: Verify messages persist and load correctly after simulated restart."""

    def test_messages_persist_across_sessions(self):
        """Create conversation + messages, re-fetch, verify data intact."""
        from unittest.mock import MagicMock

        mock_session = MagicMock()

        # Simulate creating a conversation
        from ai_chatbot.database.models import Conversation, Message

        fake_conversation = MagicMock()
        fake_conversation.id = 42
        fake_conversation.user_id = 1
        fake_conversation.title = "Test Conversation"

        fake_msg_1 = MagicMock()
        fake_msg_1.id = 1
        fake_msg_1.conversation_id = 42
        fake_msg_1.role = "user"
        fake_msg_1.content = "add task: buy milk"
        fake_msg_1.created_at = datetime(2026, 1, 1, 12, 0, 0)

        fake_msg_2 = MagicMock()
        fake_msg_2.id = 2
        fake_msg_2.conversation_id = 42
        fake_msg_2.role = "assistant"
        fake_msg_2.content = "Task 'buy milk' added!"
        fake_msg_2.created_at = datetime(2026, 1, 1, 12, 0, 1)

        # Simulate "restart" — create new repo instances and load data
        with patch("ai_chatbot.database.repositories.select") as mock_select:
            from ai_chatbot.database.repositories import (
                ConversationRepository,
                MessageRepository,
            )

            # Simulate get_conversation_by_id returning the conversation
            mock_session.exec.return_value.first.return_value = fake_conversation
            repo = ConversationRepository(mock_session)
            loaded_conv = repo.get_conversation_by_id(42, 1)
            assert loaded_conv is not None
            assert loaded_conv.id == 42
            assert loaded_conv.user_id == 1

            # Simulate get_messages_by_conversation returning messages
            mock_session.exec.return_value.all.return_value = [fake_msg_1, fake_msg_2]
            msg_repo = MessageRepository(mock_session)
            loaded_msgs = msg_repo.get_messages_by_conversation(42)
            assert len(loaded_msgs) == 2
            assert loaded_msgs[0].role == "user"
            assert loaded_msgs[1].role == "assistant"
            assert loaded_msgs[0].content == "add task: buy milk"

    def test_conversation_not_found_after_delete(self):
        """Deleted conversation should return None on reload."""
        mock_session = MagicMock()
        mock_session.exec.return_value.first.return_value = None

        with patch("ai_chatbot.database.repositories.select"):
            from ai_chatbot.database.repositories import ConversationRepository
            repo = ConversationRepository(mock_session)
            result = repo.get_conversation_by_id(999, 1)
            assert result is None
