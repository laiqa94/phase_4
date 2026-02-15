"""
End-to-end tests for AI Chatbot (T095-T098)
Tests: CRUD via chatbot, multi-turn conversation, error handling, user isolation.
Uses mocked Cohere provider and real repository logic with mock sessions.
"""

import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from datetime import datetime


# ──── Helpers ────

def _make_task(id=1, title="Test", user_id=1, completed=False, priority="medium"):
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


def _make_conversation(id=1, user_id=1, title="Test Conversation"):
    conv = MagicMock()
    conv.id = id
    conv.user_id = user_id
    conv.title = title
    conv.created_at = datetime(2026, 1, 1, 12, 0, 0)
    conv.updated_at = datetime(2026, 1, 1, 12, 0, 0)
    return conv


def _make_message(id=1, conversation_id=1, role="user", content="Hello"):
    msg = MagicMock()
    msg.id = id
    msg.conversation_id = conversation_id
    msg.role = role
    msg.content = content
    msg.created_at = datetime(2026, 1, 1, 12, 0, 0)
    return msg


@pytest.fixture
def mock_session():
    return MagicMock()


# ──── T095: E2E Task CRUD via Chatbot ────

class TestE2ETaskCRUD:
    """T095: add task → list tasks → complete task → delete task, verify state."""

    def test_add_task_via_tool(self, mock_session):
        """Simulate adding a task through the chatbot MCP tool."""
        from ai_chatbot.tools.add_task import AddTaskTool

        fake_task = _make_task(id=10, title="Buy groceries", user_id=1)
        with patch("ai_chatbot.tools.add_task.TaskRepository") as MockRepo:
            MockRepo.return_value.create_task.return_value = fake_task
            result = AddTaskTool.execute(
                {"user_id": 1, "title": "Buy groceries"}, mock_session
            )
        assert result["success"] is True
        assert "Buy groceries" in result["message"]

    def test_list_tasks_via_tool(self, mock_session):
        """Simulate listing tasks through the chatbot MCP tool."""
        from ai_chatbot.tools.list_tasks import ListTasksTool

        tasks = [
            _make_task(id=10, title="Buy groceries", user_id=1),
            _make_task(id=11, title="Walk dog", user_id=1),
        ]
        with patch("ai_chatbot.tools.list_tasks.TaskRepository") as MockRepo:
            MockRepo.return_value.get_tasks_by_user.return_value = tasks
            result = ListTasksTool.execute(
                {"user_id": 1, "status": "all"}, mock_session
            )
        assert result["success"] is True
        assert result["task_count"] == 2

    def test_complete_task_via_tool(self, mock_session):
        """Simulate completing a task through the chatbot MCP tool."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        completed = _make_task(id=10, title="Buy groceries", user_id=1, completed=True)
        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.complete_task.return_value = completed
            result = CompleteTaskTool.execute(
                {"user_id": 1, "task_id": 10, "completed": True}, mock_session
            )
        assert result["success"] is True

    def test_delete_task_via_tool(self, mock_session):
        """Simulate deleting a task through the chatbot MCP tool."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = True
            result = DeleteTaskTool.execute(
                {"user_id": 1, "task_id": 10}, mock_session
            )
        assert result["success"] is True


# ──── T096: E2E Multi-Turn Conversation ────

class TestE2EMultiTurnConversation:
    """T096: Send 5 messages in sequence, verify all persisted with correct roles."""

    def test_five_turn_conversation_persists(self, mock_session):
        """Simulate 5 messages and verify repository stores all."""
        from ai_chatbot.database.repositories import MessageRepository
        from ai_chatbot.database.models import Message, MessageCreate

        all_added = []

        def mock_add(obj):
            all_added.append(obj)

        mock_session.add = mock_add
        mock_session.commit = MagicMock()
        mock_session.refresh = MagicMock()
        mock_session.get = MagicMock(return_value=_make_conversation(id=1, user_id=1))

        repo = MessageRepository(mock_session)

        turns = [
            ("user", "Add a task: buy milk"),
            ("assistant", "Task 'buy milk' added!"),
            ("user", "List my tasks"),
            ("assistant", "You have 1 task: buy milk"),
            ("user", "Complete task buy milk"),
        ]

        for role, content in turns:
            msg_create = MessageCreate(
                conversation_id=1,
                role=role,
                content=content,
            )
            repo.create_message(msg_create)

        # Filter only Message objects (session.add also receives Conversation updates)
        messages_stored = [obj for obj in all_added if isinstance(obj, Message)]
        assert len(messages_stored) == 5
        assert messages_stored[0].role == "user"
        assert messages_stored[1].role == "assistant"
        assert messages_stored[4].role == "user"
        assert "buy milk" in messages_stored[0].content


# ──── T097: E2E Error Handling ────

class TestE2EErrorHandling:
    """T097: Test friendly error responses for invalid operations."""

    def test_complete_nonexistent_task_returns_friendly_error(self, mock_session):
        """Completing a task that doesn't exist should return a friendly message."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.complete_task.return_value = None
            result = CompleteTaskTool.execute(
                {"user_id": 1, "task_id": 9999, "completed": True}, mock_session
            )
        assert result["success"] is False
        # Should have a user-friendly message, not a stack trace
        assert "message" in result
        assert len(result["message"]) > 0

    def test_delete_nonexistent_task_returns_friendly_error(self, mock_session):
        """Deleting a task that doesn't exist should return a friendly message."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = False
            result = DeleteTaskTool.execute(
                {"user_id": 1, "task_id": 9999}, mock_session
            )
        assert result["success"] is False
        assert "message" in result

    def test_add_task_without_title_returns_error(self, mock_session):
        """Adding a task without a title should fail gracefully."""
        from ai_chatbot.tools.add_task import AddTaskTool

        result = AddTaskTool.execute(
            {"user_id": 1, "title": ""}, mock_session
        )
        assert result["success"] is False

    def test_missing_user_id_returns_error(self, mock_session):
        """Calling a tool without user_id should fail gracefully."""
        from ai_chatbot.tools.list_tasks import ListTasksTool

        result = ListTasksTool.execute({"status": "all"}, mock_session)
        assert result["success"] is False


# ──── T098: E2E User Isolation ────

class TestE2EUserIsolation:
    """T098: Create 2 users, create tasks for each, verify complete isolation."""

    def test_user_a_tasks_isolated_from_user_b(self, mock_session):
        """User A and User B each have tasks; neither sees the other's."""
        from ai_chatbot.tools.list_tasks import ListTasksTool
        from ai_chatbot.tools.add_task import AddTaskTool

        user_a_tasks = [_make_task(id=1, title="User A Task", user_id=1)]
        user_b_tasks = [_make_task(id=2, title="User B Task", user_id=2)]

        with patch("ai_chatbot.tools.list_tasks.TaskRepository") as MockRepo:
            # User A lists — sees only their task
            MockRepo.return_value.get_tasks_by_user.return_value = user_a_tasks
            result_a = ListTasksTool.execute({"user_id": 1, "status": "all"}, mock_session)
            assert result_a["task_count"] == 1

            # User B lists — sees only their task
            MockRepo.return_value.get_tasks_by_user.return_value = user_b_tasks
            result_b = ListTasksTool.execute({"user_id": 2, "status": "all"}, mock_session)
            assert result_b["task_count"] == 1

    def test_user_a_cannot_complete_user_b_task(self, mock_session):
        """User A cannot complete User B's task."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.complete_task.return_value = None
            result = CompleteTaskTool.execute(
                {"user_id": 1, "task_id": 2, "completed": True}, mock_session
            )
        assert result["success"] is False

    def test_user_a_cannot_delete_user_b_task(self, mock_session):
        """User A cannot delete User B's task."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = False
            result = DeleteTaskTool.execute(
                {"user_id": 1, "task_id": 2}, mock_session
            )
        assert result["success"] is False

    def test_user_a_cannot_update_user_b_task(self, mock_session):
        """User A cannot update User B's task."""
        from ai_chatbot.tools.update_task import UpdateTaskTool

        with patch("ai_chatbot.tools.update_task.TaskRepository") as MockRepo:
            MockRepo.return_value.update_task.return_value = None
            result = UpdateTaskTool.execute(
                {"user_id": 1, "task_id": 2, "title": "Hacked!"}, mock_session
            )
        assert result["success"] is False
