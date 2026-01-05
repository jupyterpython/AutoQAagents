"""
Error handling utilities for QA agents.
"""
import traceback
from typing import Optional, Tuple, Any


def format_exception(exc: Exception) -> Tuple[str, str]:
    """
    Format an exception into error message and stack trace.

    Args:
        exc: The exception to format

    Returns:
        Tuple[str, str]: Error message and formatted stack trace
    """
    return str(exc), ''.join(
        traceback.format_exception(type(exc), exc, exc.__traceback__)
    )


def safe_execute(
    func: Any, *args: Any, **kwargs: Any
) -> Tuple[Optional[Any], Optional[Exception]]:
    """
    Safely execute a function and return result or exception.

    Args:
        func: Function to execute
        *args: Positional arguments
        **kwargs: Keyword arguments

    Returns:
        Tuple[Optional[Any], Optional[Exception]]: (result, exception) tuple
    """
    try:
        result = func(*args, **kwargs)
        return result, None
    except Exception as err:  # Framework needs to handle all exceptions
        return None, err
