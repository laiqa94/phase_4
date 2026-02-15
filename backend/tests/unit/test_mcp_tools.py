"""
Unit tests for MCP tools (T027)
Tests: success cases, missing user_id rejection, task_not_found, user isolation
"""

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime


# ──── Fixtures ────

@pytest.fixture
def mock_session():
    """Create a mock SQLModel session."""
    return MagicMock()


def _make_task(id=1, title="Test Task", user_id=1, completed=False, priority="medium",
               description=None, due_date=None):
    """Helper: create a mock task object."""
    task = MagicMock()
    task.id = id
    task.title = title
    task.user_id = user_id
    task.completed = completed
    task.priority = priority
    task.description = description
    task.due_date = due_date
    task.created_at = datetime(2026, 1, 1, 12, 0, 0)
    task.updated_at = datetime(2026, 1, 1, 12, 0, 0)
    return task


def _make_user(id=1, email="test@example.com", username="testuser", full_name="Test User"):
    user = MagicMock()
    user.id = id
    user.email = email
    user.username = username
    user.full_name = full_name
    user.is_active = True
    return user


# ──── AddTaskTool Tests ────

class TestAddTaskTool:
    def test_success(self, mock_session):
        """T027: add_task returns success with valid input."""
        from ai_chatbot.tools.add_task import AddTaskTool

        mock_task = _make_task(id=10, title="Buy milk", user_id=1)
        with patch("ai_chatbot.tools.add_task.TaskRepository") as MockRepo:
            MockRepo.return_value.create_task.return_value = mock_task

            result = AddTaskTool.execute(
                {"user_id": 1, "title": "Buy milk"},
                mock_session
            )

        assert result["success"] is True
        assert result["task_id"] == 10
        assert result["title"] == "Buy milk"

    def test_missing_user_id(self, mock_session):
        """T027: add_task rejects when user_id is missing."""
        from ai_chatbot.tools.add_task import AddTaskTool

        result = AddTaskTool.execute({"title": "Buy milk"}, mock_session)
        assert result["success"] is False

    def test_empty_title(self, mock_session):
        """T027: add_task rejects empty title."""
        from ai_chatbot.tools.add_task import AddTaskTool

        result = AddTaskTool.execute(
            {"user_id": 1, "title": ""},
            mock_session
        )
        assert result["success"] is False


# ──── ListTasksTool Tests ────

class TestListTasksTool:
    def test_list_all(self, mock_session):
        """T027: list_tasks returns all tasks for user."""
        from ai_chatbot.tools.list_tasks import ListTasksTool

        tasks = [_make_task(id=1, title="Task A"), _make_task(id=2, title="Task B")]
        with patch("ai_chatbot.tools.list_tasks.TaskRepository") as MockRepo:
            MockRepo.return_value.get_tasks_by_user.return_value = tasks

            result = ListTasksTool.execute(
                {"user_id": 1, "status": "all"},
                mock_session
            )

        assert result["success"] is True
        assert result["task_count"] == 2
        assert len(result["tasks"]) == 2

    def test_list_pending(self, mock_session):
        """T027: list_tasks with pending filter."""
        from ai_chatbot.tools.list_tasks import ListTasksTool

        tasks = [_make_task(id=1, title="Pending Task", completed=False)]
        with patch("ai_chatbot.tools.list_tasks.TaskRepository") as MockRepo:
            MockRepo.return_value.get_tasks_by_user.return_value = tasks

            result = ListTasksTool.execute(
                {"user_id": 1, "status": "pending"},
                mock_session
            )

        assert result["success"] is True
        assert result["status_filter"] == "pending"

    def test_missing_user_id(self, mock_session):
        """T027: list_tasks rejects when user_id is missing."""
        from ai_chatbot.tools.list_tasks import ListTasksTool

        result = ListTasksTool.execute({"status": "all"}, mock_session)
        assert result["success"] is False


# ──── CompleteTaskTool Tests ────

class TestCompleteTaskTool:
    def test_success(self, mock_session):
        """T027: complete_task marks task as done."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        mock_task = _make_task(id=5, title="Done Task", completed=True)
        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.complete_task.return_value = mock_task

            result = CompleteTaskTool.execute(
                {"user_id": 1, "task_id": 5, "completed": True},
                mock_session
            )

        assert result["success"] is True
        assert result["task_id"] == 5
        assert result["completed"] is True

    def test_task_not_found(self, mock_session):
        """T027: complete_task returns failure for nonexistent task."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.complete_task.return_value = None

            result = CompleteTaskTool.execute(
                {"user_id": 1, "task_id": 999, "completed": True},
                mock_session
            )

        assert result["success"] is False

    def test_user_isolation(self, mock_session):
        """T027: complete_task cannot complete another user's task."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        with patch("ai_chatbot.tools.complete_task.TaskRepository") as MockRepo:
            # Repository returns None because task belongs to user 1, not user 2
            MockRepo.return_value.complete_task.return_value = None

            result = CompleteTaskTool.execute(
                {"user_id": 2, "task_id": 1, "completed": True},
                mock_session
            )

        assert result["success"] is False
        # Verify the repo was called with user_id=2 (enforcement at repo level)
        MockRepo.return_value.complete_task.assert_called_once_with(
            task_id=1, user_id=2, completed=True
        )

    def test_missing_user_id(self, mock_session):
        """T027: complete_task rejects when user_id is missing."""
        from ai_chatbot.tools.complete_task import CompleteTaskTool

        result = CompleteTaskTool.execute(
            {"task_id": 1, "completed": True},
            mock_session
        )
        assert result["success"] is False


# ──── DeleteTaskTool Tests ────

class TestDeleteTaskTool:
    def test_success(self, mock_session):
        """T027: delete_task removes task successfully."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = True

            result = DeleteTaskTool.execute(
                {"user_id": 1, "task_id": 3},
                mock_session
            )

        assert result["success"] is True
        assert result["task_id"] == 3

    def test_task_not_found(self, mock_session):
        """T027: delete_task returns failure for nonexistent task."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = False

            result = DeleteTaskTool.execute(
                {"user_id": 1, "task_id": 999},
                mock_session
            )

        assert result["success"] is False

    def test_user_isolation(self, mock_session):
        """T027: delete_task cannot delete another user's task."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        with patch("ai_chatbot.tools.delete_task.TaskRepository") as MockRepo:
            MockRepo.return_value.delete_task.return_value = False

            result = DeleteTaskTool.execute(
                {"user_id": 2, "task_id": 1},
                mock_session
            )

        assert result["success"] is False
        MockRepo.return_value.delete_task.assert_called_once_with(
            task_id=1, user_id=2
        )

    def test_missing_user_id(self, mock_session):
        """T027: delete_task rejects when user_id is missing."""
        from ai_chatbot.tools.delete_task import DeleteTaskTool

        result = DeleteTaskTool.execute({"task_id": 1}, mock_session)
        assert result["success"] is False


# ──── UpdateTaskTool Tests ────

class TestUpdateTaskTool:
    def test_title_update(self, mock_session):
        """T027: update_task updates title."""
        from ai_chatbot.tools.update_task import UpdateTaskTool

        mock_task = _make_task(id=1, title="Updated Title")
        with patch("ai_chatbot.tools.update_task.TaskRepository") as MockRepo:
            MockRepo.return_value.update_task.return_value = mock_task

            result = UpdateTaskTool.execute(
                {"user_id": 1, "task_id": 1, "title": "Updated Title"},
                mock_session
            )

        assert result["success"] is True
        assert "title" in result["updated_fields"]

    def test_no_fields_error(self, mock_session):
        """T027: update_task rejects when no fields to update."""
        from ai_chatbot.tools.update_task import UpdateTaskTool

        result = UpdateTaskTool.execute(
            {"user_id": 1, "task_id": 1},
            mock_session
        )
        assert result["success"] is False

    def test_task_not_found(self, mock_session):
        """T027: update_task returns failure for nonexistent task."""
        from ai_chatbot.tools.update_task import UpdateTaskTool

        with patch("ai_chatbot.tools.update_task.TaskRepository") as MockRepo:
            MockRepo.return_value.update_task.return_value = None

            result = UpdateTaskTool.execute(
                {"user_id": 1, "task_id": 999, "title": "New Title"},
                mock_session
            )

        assert result["success"] is False

    def test_user_isolation(self, mock_session):
        """T027: update_task cannot update another user's task."""
        from ai_chatbot.tools.update_task import UpdateTaskTool

        with patch("ai_chatbot.tools.update_task.TaskRepository") as MockRepo:
            MockRepo.return_value.update_task.return_value = None

            result = UpdateTaskTool.execute(
                {"user_id": 2, "task_id": 1, "title": "Hacked!"},
                mock_session
            )

        assert result["success"] is False

    def test_missing_user_id(self, mock_session):
        """T027: update_task rejects when user_id is missing."""
        from ai_chatbot.tools.update_task import UpdateTaskTool

        result = UpdateTaskTool.execute(
            {"task_id": 1, "title": "New Title"},
            mock_session
        )
        assert result["success"] is False


# ──── GetUserInfoTool Tests ────

class TestGetUserInfoTool:
    def test_success(self, mock_session):
        """T027: get_user_info returns user data."""
        from ai_chatbot.tools.get_user_info import GetUserInfoTool

        mock_user = _make_user(id=1)
        with patch("ai_chatbot.tools.get_user_info.UserRepository") as MockRepo:
            MockRepo.return_value.get_user_by_id.return_value = mock_user

            result = GetUserInfoTool.execute({"user_id": 1}, mock_session)

        assert result["success"] is True
        assert result["user_id"] == 1
        assert result["email"] == "test@example.com"

    def test_user_not_found(self, mock_session):
        """T027: get_user_info returns failure for nonexistent user."""
        from ai_chatbot.tools.get_user_info import GetUserInfoTool

        with patch("ai_chatbot.tools.get_user_info.UserRepository") as MockRepo:
            MockRepo.return_value.get_user_by_id.return_value = None

            result = GetUserInfoTool.execute({"user_id": 999}, mock_session)

        assert result["success"] is False

    def test_missing_user_id(self, mock_session):
        """T027: get_user_info rejects when user_id is missing."""
        from ai_chatbot.tools.get_user_info import GetUserInfoTool

        result = GetUserInfoTool.execute({}, mock_session)
        assert result["success"] is False
