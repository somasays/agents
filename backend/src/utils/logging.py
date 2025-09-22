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
    Configure structured logging with file output and clean console.

    Args:
        run_id: Optional run ID to include in all log messages
        debug: If True, enable verbose file logging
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

    # Configure standard library logging
    logging.basicConfig(
        level=logging.DEBUG,  # Capture everything
        handlers=handlers,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Completely silence agno and third-party loggers in console
    # They will still log to file
    agno_logger = logging.getLogger("agno")
    agno_logger.setLevel(logging.DEBUG)  # Capture all for file
    agno_logger.propagate = True  # Allow file logging

    # Add a filter to prevent agno warnings from reaching console
    class SuppressAgnoWarnings(logging.Filter):
        def filter(self, record):
            # Filter out agno warnings and info messages
            if record.name.startswith("agno") and record.levelno <= logging.WARNING:
                return False
            return True

    # If we have console output, apply the filter
    root_logger = logging.getLogger()
    for handler in root_logger.handlers:
        if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stderr:
            handler.addFilter(SuppressAgnoWarnings())

    # Silence noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("anthropic").setLevel(logging.WARNING)
    logging.getLogger("agno").setLevel(logging.DEBUG)  # Keep DEBUG for file
    logging.getLogger("agno.utils").setLevel(logging.ERROR)  # Only errors
    logging.getLogger("agno.utils.string").setLevel(logging.ERROR)  # Only errors
    logging.getLogger("agno.agent").setLevel(logging.ERROR)  # Only errors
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
    Log a tool call with parameters.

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

    logger = get_logger(__name__)
    logger.info("Tool call started", **context)

    return context


def log_tool_result(context: Dict[str, Any], success: bool, result: Any = None, error: str = None) -> None:
    """
    Log the result of a tool call.

    Args:
        context: Context from log_tool_call
        success: Whether the call succeeded
        result: Result data if successful
        error: Error message if failed
    """
    logger = get_logger(__name__)
    context.update({
        "tool_event": "tool_call_end",
        "success": success,
    })

    # Always log the tool result summary for successful calls
    if success:
        logger.info("Tool call succeeded", **context, result_summary=str(result)[:200])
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