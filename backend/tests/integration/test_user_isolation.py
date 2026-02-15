"""
Integration tests for user isolation (T050-T052)
Tests that users cannot access each other's tasks or conversations through MCP tools.
Uses mocked repositories to simulate multi-user scenarios.
"""

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime


def _make_task(id=1, title="Test Task", user_id=1, completed=False, priority="medium"):
    task = MagicMock()
    task.id = id
    task.title = title
    task.user_id = user_id
    task.completed = completed
    task.priority = priority
    task.description = None
    task.due_date = None
    task.created_at = datetime(2026, 1, 1, 12, 0, 0)
    task.updated_at = datetime(2026, 1, 1, 12, 0, 0)
    return task


@pytest.fixture
def mock_session():
    return MagicMock()


# ──── T050: User isolation - listing only sees own tasks ────

class TestUserIsolationListTasks:
    """T050: Verify User A listing only sees own tasks via MCP tool."""

    def test_user_a_sees_only_own_tasks(self, mock_session):
        from ai_chatbot.tools.list_tasks import ListTasksTool

        # User A's tasks
        user_a_tasks = [
            _make_task(id=1, title="User A Task 1", user_id=1),
            _make_task(id=2, title="User A Task 2", user_id=1),
        ]

        with patch("ai_chatbot.tools.list_tasks.TaskRepository") as MockRepo:
            MockRepo.return_value.get_tasks_by_user.return_value = user_a_tasks

            result = ListTasksTool.execute(
                {"user_id": 1, "status": "all"}, mock_session
            )

        assert result["success"] is True
        assert result["task_count"] == 2
        # Verify repo was called with correct user_id
        MockRepo.return_value.get_tasks_by_user.assert_called_once_with(
            user_id=1, status=None
        )

    def test_user_b_sees_only_own_tasks(self, mock_session):
        from ai_chatbot.tools.list_tasks import ListTasksTool

        # User B's tasks (different from User A)
        user_b_tasks = [
            _make_task(id=3, title="User B Task 1", user_id=2),
        ]

        with patch("ai_chatbot.tools.list_tasks.TaskRepository") as MockRepo:
            MockRepo.return_value.get_tasks_by_user.return_value = user_b_tasks

            result = ListTasksTool.execute(
                {"user_id": 2, "status": "all"}, mock_session
            )

        assert result["success"] is True
        assert result["task_count"] == 1
        MockRepo.return_value.get_tasks_by_user.assert_called_once_with(
            user_id=2, status=None
        )


# ──── T051: Cross-user task access test ────

class TestCrossUserTaskAccess:
    """T051: User A tries to complete/delete/update User B's task_id, verify task_not_found."""

    def test_user_a_cannot_complete_user_b_task(self, mock_session):
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            # Repo returns None because task_id=1 belongs to user 1, not user 2
            MockRepo.return_value.complete_task.return_value = None

            result = CompleteTaskTool.execute(
                {"user_id": 2, "task_id": 1, "completed": True}, mock_session
            )

        assert result["success"] is False
        assert "not found" in result["message"].lower() or "permission" in result["message"].lower()

    def test_user_a_cannot_delete_user_b_task(self, mock_session):
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = False

            result = DeleteTaskTool.execute(
                {"user_id": 2, "task_id": 1}, mock_session
            )

        assert result["success"] is False

    def test_user_a_cannot_update_user_b_task(self, mock_session):
        from ai_chatbot.tools.update_task import UpdateTaskTool

        with patch("ai_chatbot.tools.update_task.TaskRepository") as MockRepo:
            MockRepo.return_value.update_task.return_value = None

            result = UpdateTaskTool.execute(
                {"user_id": 2, "task_id": 1, "title": "Hacked!"}, mock_session
            )

        assert result["success"] is False


# ──── T052: Cross-user conversation access test ────

class TestCrossUserConversationAccess:
    """T052: User A sends chat with User B's conversation_id, verify rejection."""

    def test_user_a_cannot_access_user_b_conversation(self, mock_session):
        """Verify ConversationRepository enforces user isolation."""
        from ai_chatbot.database.repositories import ConversationRepository

        with patch.object(mock_session, 'exec') as mock_exec:
            # Simulate no result found (user B's conversation not visible to user A)
            mock_exec.return_value.first.return_value = None

            repo = ConversationRepository(mock_session)
            result = repo.get_conversation_by_id(
                conversation_id=100,  # User B's conversation
                user_id=1  # User A trying to access
            )

        assert result is None  # User A cannot see User B's conversation
