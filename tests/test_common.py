"""
Tests for the common utilities and types.
"""
from datetime import datetime, timedelta
from src.agents.common import TestStatus, TestPriority, TestResult, TestCase
from datetime import datetime, timedelta
from src.agents.common import TestStatus, TestPriority, TestResult, TestCase


def test_test_status_enum():
    """Test TestStatus enum values."""
    assert TestStatus.PASSED.value == "passed"
    assert TestStatus.FAILED.value == "failed"
    assert TestStatus.ERROR.value == "error"
    assert TestStatus.SKIPPED.value == "skipped"
    assert TestStatus.NOT_RUN.value == "not_run"


def test_test_priority_enum():
    """Test TestPriority enum values."""
    assert TestPriority.HIGH.value == "high"
    assert TestPriority.MEDIUM.value == "medium"
    assert TestPriority.LOW.value == "low"


def test_test_result_duration():
    """Test TestResult duration calculation."""
    start_time = datetime.now()
    end_time = start_time + timedelta(seconds=5)

    result = TestResult(
        test_id="test1",
        status=TestStatus.PASSED,
        start_time=start_time,
        end_time=end_time
    )

    assert result.duration() == 5.0

    # Test with no end time
    result_no_end = TestResult(
        test_id="test2",
        status=TestStatus.NOT_RUN,
        start_time=start_time
    )

    assert result_no_end.duration() == 0.0


def test_test_case_creation():
    """Test TestCase creation and validation."""
    test_case = TestCase(
        test_id="test1",
        name="Test Case 1",
        description="Test description",
        priority=TestPriority.HIGH,
        tags=["unit", "critical"],
        parameters={"param1": "value1"},
        dependencies=["test0"],
        timeout=30.0
    )

    assert test_case.test_id == "test1"
    assert test_case.name == "Test Case 1"
    assert test_case.description == "Test description"
    assert test_case.priority == TestPriority.HIGH
    assert test_case.tags == ["unit", "critical"]
    assert test_case.parameters == {"param1": "value1"}
    assert test_case.dependencies == ["test0"]
    assert test_case.timeout == 30.0


def test_test_result_metadata():
    """Test TestResult metadata handling."""
    result = TestResult(
        test_id="test1",
        status=TestStatus.PASSED,
        start_time=datetime.now(),
        metadata={"key1": "value1"}
    )

    assert result.metadata == {"key1": "value1"}
