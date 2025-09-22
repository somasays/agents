"""Clean console output filter to suppress agno warnings."""

import logging
from rich.console import Console
from rich.logging import RichHandler


class CleanConsoleHandler(RichHandler):
    """Custom Rich handler that filters out agno warnings."""

    def emit(self, record):
        """Only emit non-agno warnings and errors."""
        # Skip agno warnings
        if record.name.startswith('agno') and record.levelno <= logging.WARNING:
            return

        # Skip messages containing specific phrases
        skip_phrases = [
            "Failed to parse cleaned JSON",
            "All parsing attempts failed",
            "Failed to convert response to output_schema",
            "Validation failed on merged data"
        ]

        if any(phrase in record.getMessage() for phrase in skip_phrases):
            return

        # Let everything else through
        super().emit(record)


def setup_clean_console():
    """Set up clean console output."""
    # Remove existing console handlers
    root_logger = logging.getLogger()
    handlers_to_remove = []
    for handler in root_logger.handlers:
        if isinstance(handler, (logging.StreamHandler, RichHandler)):
            handlers_to_remove.append(handler)

    for handler in handlers_to_remove:
        root_logger.removeHandler(handler)

    # Add our clean console handler
    console_handler = CleanConsoleHandler(
        console=Console(stderr=True),
        show_time=False,
        show_path=False,
        markup=True,
        rich_tracebacks=True,
        tracebacks_show_locals=False
    )
    console_handler.setLevel(logging.ERROR)  # Only show errors in console
    root_logger.addHandler(console_handler)