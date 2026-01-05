"""
Tests for the Unit Test Agent.
"""
from datetime import datetime
import pytest
from src.agents.common import TestCase, TestPriority, TestStatus
from src.agents.unit_test_agent import UnitTestAgent


@pytest.fixture
def test_case() -> TestCase:
    """Create a test case for testing."""
    return TestCase(
        test_id="test1",
        name="Test Case 1",
        description="Test description",
        priority=TestPriority.HIGH,
        tags=["unit"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )


@pytest.fixture
def agent() -> UnitTestAgent:
    """Create a UnitTestAgent instance for testing."""
    return UnitTestAgent({"test_mode": True})


def test_agent_initialization(agent: UnitTestAgent):
    """Test agent initialization."""
    assert agent.config == {"test_mode": True}
    assert agent.test_cases == []
    assert agent.results == {}


def test_add_test_case(agent: UnitTestAgent, test_case: TestCase):
    """Test adding a test case."""
    agent.add_test_case(test_case)

    assert len(agent.test_cases) == 1
    assert agent.test_cases[0] == test_case

    # Check metadata
    metadata = agent.get_metadata(f"test_case_{test_case.test_id}")
    assert metadata is not None
    assert "added" in metadata
    assert metadata["status"] == TestStatus.NOT_RUN


def test_process_invalid_input(agent: UnitTestAgent):
    """Test processing with invalid input."""
    with pytest.raises(ValueError) as exc:
        agent.process("invalid")
    assert "Input data must be a dictionary" in str(exc.value)


def test_process_test_case(agent: UnitTestAgent, test_case: TestCase):
    """Test processing a test case."""
    agent.add_test_case(test_case)
    results = agent.process({"param": "value"})

    assert len(results) == 1
    assert test_case.test_id in results

    result = results[test_case.test_id]
    assert result.test_id == test_case.test_id
    assert result.status == TestStatus.PASSED
    assert isinstance(result.start_time, datetime)
    assert isinstance(result.end_time, datetime)
    assert result.error_message is None
    assert result.stack_trace is None


def test_validate_test_case(agent: UnitTestAgent, test_case: TestCase):
    """Test test case validation."""
    assert agent.validate(test_case) is True
    assert agent.validate({"valid": "dict"}) is True
    assert agent.validate("invalid") is False


def test_process_with_error(agent: UnitTestAgent):
    """Test processing with an error."""
    def failing_test(self, test_case, context) -> None:
        raise ValueError("Test error")

    test_case = TestCase(
        test_id="failing_test",
        name="Failing Test",
        description="Test that fails",
        priority=TestPriority.HIGH,
        tags=["unit"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )

    agent.add_test_case(test_case)
    agent._execute_test = failing_test.__get__(agent)  # type: ignore

    results = agent.process({})
    result = results[test_case.test_id]

    assert result.status == TestStatus.ERROR
    assert result.error_message is not None
    assert "Test error" in result.error_message
    assert result.stack_trace is not None


def test_process_with_type_error(agent: UnitTestAgent):
    """Test processing with a TypeError."""
    def failing_test(self, test_case, context) -> None:
        raise TypeError("Invalid type")

    test_case = TestCase(
        test_id="type_error_test",
        name="Type Error Test",
        description="Test that raises TypeError",
        priority=TestPriority.HIGH,
        tags=["unit"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )

    agent.add_test_case(test_case)
    agent._execute_test = failing_test.__get__(agent)  # type: ignore

    results = agent.process({})
    result = results[test_case.test_id]

    assert result.status == TestStatus.ERROR
    assert result.error_message is not None
    assert "Invalid type" in result.error_message
    assert result.stack_trace is not None


def test_process_with_assertion_error(agent: UnitTestAgent):
    """Test processing with an AssertionError."""
    def failing_test(self, test_case, context) -> None:
        raise AssertionError("Test assertion failed")

    test_case = TestCase(
        test_id="assertion_error_test",
        name="Assertion Error Test",
        description="Test that raises AssertionError",
        priority=TestPriority.HIGH,
        tags=["unit"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )

    agent.add_test_case(test_case)
    agent._execute_test = failing_test.__get__(agent)  # type: ignore

    results = agent.process({})
    result = results[test_case.test_id]

    assert result.status == TestStatus.ERROR
    assert result.error_message is not None
    assert "Test assertion failed" in result.error_message
    assert result.stack_trace is not None


def test_process_with_mock_errors(agent: UnitTestAgent):
    """Test processing with different mock error types."""
    error_types = ["TypeError", "AssertionError", "ValueError", "CustomError"]
    error_messages = {
        "TypeError": "Type error test",
        "AssertionError": "Assertion error test",
        "ValueError": "Value error test",
        "CustomError": "Custom error test"
    }

    for error_type in error_types:
        test_case = TestCase(
            test_id=f"{error_type.lower()}_test",
            name=f"{error_type} Test",
            description=f"Test that raises {error_type}",
            priority=TestPriority.HIGH,
            tags=["unit"],
            parameters={
                "mock_error": True,
                "mock_error_type": error_type,
                "mock_error_message": error_messages[error_type]
            },
            dependencies=[],
            timeout=30.0
        )

        agent.add_test_case(test_case)
        results = agent.process({})
        result = results[test_case.test_id]

        assert result.status == TestStatus.ERROR
        assert result.error_message is not None
        assert error_messages[error_type] in result.error_message
        assert result.stack_trace is not None


def test_process_successful_test(agent: UnitTestAgent):
    """Test successful test execution."""
    test_case = TestCase(
        test_id="success_test",
        name="Success Test",
        description="Test that succeeds",
        priority=TestPriority.HIGH,
        tags=["unit"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )

    agent.add_test_case(test_case)
    results = agent.process({})
    result = results[test_case.test_id]

    assert result.status == TestStatus.PASSED
    assert result.error_message is None
    assert result.stack_trace is None

    metadata = agent.get_metadata(f"test_execution_{test_case.test_id}")
    assert metadata is not None
    assert metadata["success"] is True
    assert "start" in metadata
