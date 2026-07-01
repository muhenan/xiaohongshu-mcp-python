"""Shared logging configuration for CLI tools and the MCP server."""

import sys
from loguru import logger


# Common log format components
_TIMESTAMP = "<green>{time:YYYY-MM-DD HH:mm:ss}</green>"
_LEVEL = "<level>{level: <8}</level>"
_LOCATION = "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan>"


def configure_cli_logger(level: str = "INFO", include_location: bool = True) -> None:
    """Configure loguru for CLI tools (output to stderr).

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR).
        include_location: Whether to include file/function/line in output.
    """
    if include_location:
        fmt = f"{_TIMESTAMP} | {_LEVEL} | {_LOCATION} - <level>{{message}}</level>"
    else:
        fmt = f"{_TIMESTAMP} | {_LEVEL} | <level>{{message}}</level>"

    logger.configure(
        handlers=[
            {
                "sink": sys.stderr,
                "format": fmt,
                "level": level,
            }
        ]
    )


def configure_server_logger(log_file: str = "logs/mcp_server.log") -> None:
    """Configure loguru for the MCP server (stderr + rotating file).

    Args:
        log_file: Path to the log file.
    """
    logger.configure(
        handlers=[
            {
                "sink": sys.stderr,
                "format": f"{_TIMESTAMP} | {_LEVEL} | <cyan>{{message}}</cyan>",
                "level": "INFO",
            },
            {
                "sink": log_file,
                "format": "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                          "{name}:{function}:{line} - {message}",
                "level": "INFO",
                "rotation": "10 MB",
            },
        ]
    )
