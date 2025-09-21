"""Structured logging configuration using structlog."""

import logging
import sys
from typing import Any, Dict, Optional

import structlog
from rich.console import Console
from rich.logging import RichHandler

from src.config.settings import get_settings

# Rich console for beautiful output
console = Console()


def setup_logging(run_id: Optional[str] = None) -> None:
    """
    Configure structured logging with structlog and rich.

    Args:
        run_id: Optional run ID to include in all log messages
    """
    settings = get_settings()

    # Configure standard library logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        handlers=[
            RichHandler(
                console=console,
                rich_tracebacks=True,
                tracebacks_show_locals=True,
            )
        ],
    )

    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            add_run_id(run_id) if run_id else lambda _, __, event_dict: event_dict,
            structlog.dev.ConsoleRenderer(colors=True) if sys.stderr.isatty()
            else structlog.processors.JSONRenderer(),
        ],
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
    logger = get_logger(__name__)
    context = {
        "tool": tool_name,
        "params": params,
        "tool_event": "tool_call_start",
    }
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

    if success:
        logger.info("Tool call succeeded", **context, result_summary=str(result)[:200])
    else:
        logger.error("Tool call failed", **context, error=error)


def log_agent_step(agent_name: str, step: str, details: Optional[Dict[str, Any]] = None) -> None:
    """
    Log an agent execution step.

    Args:
        agent_name: Name of the agent
        step: Step description
        details: Additional step details
    """
    logger = get_logger(__name__)
    context = {
        "agent": agent_name,
        "step": step,
        "step_type": "agent_step",
    }
    if details:
        context.update(details)
    logger.info(f"Agent step: {step}", **context)