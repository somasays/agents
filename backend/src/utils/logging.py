"""Structured logging configuration with clean console output."""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Any, Dict, Optional

import structlog
from rich.console import Console

from src.config.settings import get_settings

# Rich console for beautiful output (separate from logging)
console = Console()

# Global debug mode flag
DEBUG_MODE = False


def setup_logging(run_id: Optional[str] = None, debug: bool = False) -> None:
    """
    Configure structured logging with file output and optional console debug.

    Args:
        run_id: Optional run ID to include in all log messages
        debug: If True, show logs in console; otherwise only log to file
    """
    global DEBUG_MODE
    DEBUG_MODE = debug

    settings = get_settings()

    # Create logs directory
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # Configure handlers
    handlers = []

    # Always add file handler for full logging
    file_handler = RotatingFileHandler(
        log_dir / "investment_flow.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    handlers.append(file_handler)

    # Only add console handler in debug mode, and only for errors
    if debug:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(logging.INFO)
        handlers.append(console_handler)

    # Configure standard library logging
    logging.basicConfig(
        level=logging.DEBUG,  # Capture everything
        handlers=handlers,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Silence noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("anthropic").setLevel(logging.WARNING)
    logging.getLogger("agno").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    # Configure structlog
    processors = [
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.CallsiteParameterAdder(
            parameters=[structlog.processors.CallsiteParameter.FILENAME,
                        structlog.processors.CallsiteParameter.LINENO],
        ),
    ]

    if run_id:
        processors.append(add_run_id(run_id))

    # Use JSON renderer for file output
    processors.append(structlog.processors.JSONRenderer())

    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def add_run_id(run_id: str):
    """Add run_id to all log messages."""
    def processor(logger, method_name, event_dict):
        event_dict["run_id"] = run_id
        return event_dict
    return processor


def get_logger(name: Optional[str] = None, **kwargs) -> structlog.stdlib.BoundLogger:
    """
    Get a logger instance.

    Args:
        name: Logger name (usually __name__)
        **kwargs: Additional context to bind to the logger

    Returns:
        Configured logger instance
    """
    logger = structlog.get_logger(name)
    if kwargs:
        logger = logger.bind(**kwargs)
    return logger


class LogContext:
    """Context manager for temporary log context."""

    def __init__(self, logger: structlog.stdlib.BoundLogger, **context):
        self.logger = logger
        self.context = context
        self.token = None

    def __enter__(self):
        self.token = structlog.contextvars.bind_contextvars(**self.context)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.token:
            structlog.contextvars.unbind_contextvars(*self.context.keys())


def log_tool_call(tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Log a tool call with parameters (only in debug mode).

    Args:
        tool_name: Name of the tool being called
        params: Parameters passed to the tool

    Returns:
        Log context dict
    """
    context = {
        "tool": tool_name,
        "params": params,
        "tool_event": "tool_call_start",
    }

    if DEBUG_MODE:
        logger = get_logger(__name__)
        logger.debug("Tool call started", **context)

    return context


def log_tool_result(context: Dict[str, Any], success: bool, result: Any = None, error: str = None) -> None:
    """
    Log the result of a tool call (only in debug mode).

    Args:
        context: Context from log_tool_call
        success: Whether the call succeeded
        result: Result data if successful
        error: Error message if failed
    """
    if not DEBUG_MODE:
        return

    logger = get_logger(__name__)
    context.update({
        "tool_event": "tool_call_end",
        "success": success,
    })

    if success:
        logger.debug("Tool call succeeded", **context, result_summary=str(result)[:200])
    else:
        logger.error("Tool call failed", **context, error=error)


def log_agent_step(agent_name: str, step: str, details: Optional[Dict[str, Any]] = None) -> None:
    """
    Log an agent execution step (only in debug mode).

    Args:
        agent_name: Name of the agent
        step: Step description
        details: Additional step details
    """
    if not DEBUG_MODE:
        return

    logger = get_logger(__name__)
    context = {
        "agent": agent_name,
        "step": step,
        "step_type": "agent_step",
    }
    if details:
        context.update(details)
    logger.debug(f"Agent step: {step}", **context)