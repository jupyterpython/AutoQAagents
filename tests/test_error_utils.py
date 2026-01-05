"""
Tests for the error utilities.
"""
from src.agents.error_utils import format_exception, safe_execute


def test_format_exception():
    """Test exception formatting."""
    try:
        raise ValueError("Test error")
    except Exception as e:
        error_msg, stack_trace = format_exception(e)

        assert error_msg == "Test error"
        assert isinstance(stack_trace, str)
        assert "ValueError: Test error" in stack_trace
        assert "test_error_utils.py" in stack_trace


def test_safe_execute_success():
    """Test successful function execution."""
    def test_func(x: int, y: int) -> int:
        return x + y

    result, error = safe_execute(test_func, 1, 2)

    assert result == 3
    assert error is None


def test_safe_execute_failure():
    """Test function execution with error."""
    def test_func() -> None:
        raise ValueError("Test error")

    result, error = safe_execute(test_func)

    assert result is None
    assert isinstance(error, ValueError)
    assert str(error) == "Test error"


def test_safe_execute_with_kwargs():
    """Test function execution with keyword arguments."""
    def test_func(*, x: int, y: int) -> int:
        return x * y

    result, error = safe_execute(test_func, x=2, y=3)

    assert result == 6
    assert error is None
