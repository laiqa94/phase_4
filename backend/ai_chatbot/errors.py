"""
Structured error response builder for AI Todo Chatbot.
Maps error codes to user-friendly messages and provides consistent error formatting.
"""

from typing import Optional, Dict, Any
from enum import Enum


class ErrorCode(str, Enum):
    """Machine-readable error codes for chatbot operations."""
    TASK_NOT_FOUND = "task_not_found"
    ALREADY_COMPLETED = "already_completed"
    VALIDATION_ERROR = "validation_error"
    MISSING_USER_ID = "missing_user_id"
    DATABASE_ERROR = "database_error"
    AUTH_REQUIRED = "auth_required"
    RATE_LIMITED = "rate_limited"
    AI_UNAVAILABLE = "ai_unavailable"
    AI_TIMEOUT = "ai_timeout"
    UNKNOWN_TOOL = "unknown_tool"
    INTERNAL_ERROR = "internal_error"


# User-friendly messages for each error code
ERROR_MESSAGES: Dict[str, str] = {
    ErrorCode.TASK_NOT_FOUND: "I couldn't find that task. It may have been deleted or doesn't belong to you.",
    ErrorCode.ALREADY_COMPLETED: "That task is already marked as completed.",
    ErrorCode.VALIDATION_ERROR: "The input provided is invalid. Please check and try again.",
    ErrorCode.MISSING_USER_ID: "Authentication is required to perform this action.",
    ErrorCode.DATABASE_ERROR: "I'm having trouble connecting to the database. Please try again in a moment.",
    ErrorCode.AUTH_REQUIRED: "Please log in to use the chatbot.",
    ErrorCode.RATE_LIMITED: "Too many requests. Please wait a moment and try again.",
    ErrorCode.AI_UNAVAILABLE: "The AI assistant is temporarily unavailable. Your tasks are safe, and you can still use the task list.",
    ErrorCode.AI_TIMEOUT: "The AI is taking longer than expected. Please try again.",
    ErrorCode.UNKNOWN_TOOL: "I don't know how to perform that action.",
    ErrorCode.INTERNAL_ERROR: "Something went wrong. Please try again in a moment.",
}


def build_error_response(
    error_code: str,
    message: Optional[str] = None,
    retry_after: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Build a structured error response.

    Args:
        error_code: Machine-readable error code from ErrorCode enum.
        message: Optional override for the user-friendly message.
        retry_after: Optional seconds to wait before retrying.

    Returns:
        Structured error dict with success=False, error code, and message.
    """
    friendly_message = message or ERROR_MESSAGES.get(error_code, ERROR_MESSAGES[ErrorCode.INTERNAL_ERROR])

    response: Dict[str, Any] = {
        "success": False,
        "error": error_code,
        "message": friendly_message,
    }

    if retry_after is not None:
        response["retry_after"] = retry_after

    return response


def build_tool_error(
    error_code: str,
    message: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build an error response specifically for MCP tool failures.

    Args:
        error_code: Machine-readable error code.
        message: Optional override message.

    Returns:
        Tool-compatible error dict.
    """
    return build_error_response(error_code, message)
