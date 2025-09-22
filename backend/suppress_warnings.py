"""Startup script to suppress all warnings."""
import warnings
import logging
import sys
import os

# Suppress all warnings
warnings.filterwarnings('ignore')
os.environ['PYTHONWARNINGS'] = 'ignore'

# Configure root logger first
logging.basicConfig(level=logging.ERROR, format='')

# Suppress all agno logging
for logger_name in ['agno', 'agno.utils', 'agno.utils.string', 'agno.agent', 'agno.agent.agent']:
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.ERROR)
    logger.propagate = False
    logger.handlers = []

# Monkey patch Rich's console to filter warnings
from rich.console import Console
from rich.logging import RichHandler

original_log = RichHandler.emit

def filtered_emit(self, record):
    """Filter out agno warnings from Rich output."""
    skip_phrases = [
        "Failed to parse cleaned JSON",
        "All parsing attempts failed",
        "Failed to convert response to output_schema",
        "Validation failed on merged data"
    ]

    if record.name.startswith('agno'):
        return

    if any(phrase in record.getMessage() for phrase in skip_phrases):
        return

    if record.levelno == logging.WARNING:
        return

    original_log(self, record)

RichHandler.emit = filtered_emit

# Also override the default console print for warnings
original_print = Console.print

def filtered_print(self, *args, **kwargs):
    """Filter out warning messages from console."""
    if args and len(args) > 0:
        first_arg = str(args[0])
        if 'WARNING' in first_arg or 'Failed to parse' in first_arg or 'Failed to convert' in first_arg:
            return
    original_print(self, *args, **kwargs)

Console.print = filtered_print