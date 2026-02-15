"""
Server startup script for AI Todo Chatbot
"""

import logging
from .main import app
import uvicorn
import os

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    reload = os.getenv("RELOAD", "false").lower() == "true"

    logger.info("server_start: host=%s port=%s reload=%s", host, port, reload)

    uvicorn.run(
        "backend.ai_chatbot.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )