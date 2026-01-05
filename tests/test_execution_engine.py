"""
Tests for the Test Execution Engine.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime

import pytest
from src.agents.base_agent import BaseAgent
from src.agents.common import TestCase, TestResult, TestStatus, TestPriority
from src.engine.execution_engine import TestExecutionEngine
from src.metadata.config_manager import ConfigManager
from src.metadata.result_manager import ResultManager


class TestAgent(BaseAgent):
    """Test implementation of BaseAgent."""
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.test_cases: List[TestCase] = []

    def add_test_case(self, test_case: TestCase) -> None:
        """Add a test case."""
        self.test_cases.append(test_case)

    def process(self, input_data: Any) -> Dict[str, TestResult]:
        """Process test cases."""
        results = {}
        for test_case in self.test_cases:
            results[test_case.test_id] = TestResult(
                test_id=test_case.test_id,
                status=TestStatus.PASSED,
                start_time=datetime.now()
            )
        return results

    def validate(self, data: Any) -> bool:
        """Validate test case."""
        return isinstance(data, TestCase)


class FailingAgent(TestAgent):
    """Agent that fails all tests."""
    def process(self, input_data: Any) -> Dict[str, TestResult]:
        """Process test cases with failures."""
        results = {}
        for test_case in self.test_cases:
            results[test_case.test_id] = TestResult(
                test_id=test_case.test_id,
                status=TestStatus.FAILED,
                start_time=datetime.now(),
                error_message="Test failed"
            )
        return results


class ErrorInAddTestAgent(TestAgent):
    """Agent that raises an error in add_test_case."""
    def add_test_case(self, test_case: TestCase) -> None:
        """Raise an error when adding test case."""
        raise ValueError("Error adding test case")


class ErrorInValidationAgent(TestAgent):
    """Agent that raises an error in validation."""
    def validate(self, data: Any) -> bool:
        """Always raise an error during validation."""
        raise ValueError("Validation error")


class ErrorInExecutionAgent(TestAgent):
    """Agent that raises an error during execution."""
    def process(self, input_data: Any) -> Dict[str, TestResult]:
        """Raise an error during test execution."""
        raise RuntimeError("Error during test execution")


@pytest.fixture
def config_manager():
    """Create a ConfigManager instance."""
    return ConfigManager()


@pytest.fixture
def result_manager():
    """Create a ResultManager instance."""
    return ResultManager()


@pytest.fixture
def engine(config_manager, result_manager):
    """Create a TestExecutionEngine instance."""
    return TestExecutionEngine(config_manager, result_manager)


@pytest.fixture
def test_cases():
    """Create test cases."""
    return [
        TestCase(
            test_id="test1",
            name="Test 1",
            description="First test",
            priority=TestPriority.HIGH,
            tags=["unit"],
            parameters={},
            dependencies=[],
            timeout=30.0
        ),
        TestCase(
            test_id="test2",
            name="Test 2",
            description="Second test",
            priority=TestPriority.MEDIUM,
            tags=["unit"],
            parameters={},
            dependencies=[],
            timeout=30.0
        )
    ]


def test_register_agent(engine):
    """Test agent registration."""
    engine.register_agent("agent1", TestAgent)
    assert "agent1" in engine.agents
    assert isinstance(engine.agents["agent1"], TestAgent)


def test_register_agent_with_config(engine):
    """Test agent registration with configuration."""
    config = {"key": "value"}
    engine.register_agent("agent1", TestAgent, config)
    assert engine.agents["agent1"].config == config


def test_register_agent_with_invalid_class(engine):
    """Test agent registration with invalid agent class."""
    class InvalidAgent:
        pass

    with pytest.raises(TypeError) as exc_info:
        engine.register_agent("invalid", InvalidAgent)
    assert "Agent class must be a subclass of BaseAgent" in str(exc_info.value)


def test_register_agent_with_initialization_error(engine):
    """Test agent registration with initialization error."""
    class ErrorAgent(BaseAgent):
        def __init__(self, config=None):
            super().__init__(config)
            raise ValueError("Initialization error")

        def process(self, input_data: Any) -> Any:
            return {}

        def validate(self, data: Any) -> bool:
            return True

    with pytest.raises(ValueError) as exc_info:
        engine.register_agent("error_agent", ErrorAgent)
    assert "Initialization error" in str(exc_info.value)
def test_register_agent_duplicate(engine):
    """Test registering an agent with an existing ID."""
    engine.register_agent("agent1", TestAgent)
    # Should log warning and replace existing agent
    engine.register_agent("agent1", TestAgent)
    assert "agent1" in engine.agents
    assert isinstance(engine.agents["agent1"], TestAgent)


def test_add_test_cases(engine, test_cases):
    """Test adding test cases to an agent."""
    engine.register_agent("agent1", TestAgent)
    engine.add_test_cases("agent1", test_cases)

    agent = engine.agents["agent1"]
    assert len(agent.test_cases) == len(test_cases)
    assert all(tc in agent.test_cases for tc in test_cases)


def test_add_test_cases_invalid_agent(engine, test_cases):
    """Test adding test cases to an invalid agent."""
    with pytest.raises(KeyError):
        engine.add_test_cases("invalid_agent", test_cases)


def test_execute_tests_sequential(engine, test_cases):
    """Test sequential test execution."""
    engine.register_agent("agent1", TestAgent)
    engine.add_test_cases("agent1", test_cases)

    results = engine.execute_tests(parallel=False)
    assert "agent1" in results
    assert len(results["agent1"]) == len(test_cases)
    assert all(r.status == TestStatus.PASSED for r in results["agent1"])


def test_execute_tests_parallel(engine, test_cases):
    """Test parallel test execution."""
    engine.register_agent("agent1", TestAgent)
    engine.register_agent("agent2", TestAgent)

    engine.add_test_cases("agent1", test_cases)
    engine.add_test_cases("agent2", test_cases)

    results = engine.execute_tests(parallel=True)
    assert len(results) == 2
    assert all(len(r) == len(test_cases) for r in results.values())


def test_execute_tests_with_failure(engine, test_cases):
    """Test execution with failing tests."""
    engine.register_agent("agent1", FailingAgent)
    engine.add_test_cases("agent1", test_cases)

    results = engine.execute_tests()
    assert all(r.status == TestStatus.FAILED for r in results["agent1"])


def test_get_results_filtering(engine, test_cases):
    """Test result filtering."""
    engine.register_agent("agent1", TestAgent)
    engine.register_agent("agent2", FailingAgent)

    engine.add_test_cases("agent1", test_cases)
    engine.add_test_cases("agent2", test_cases)

    engine.execute_tests()

    # Filter by agent
    agent1_results = engine.get_results("agent1")
    assert all(r.status == TestStatus.PASSED for r in agent1_results)

    # Filter by status
    failed_results = engine.get_results(status=TestStatus.FAILED)
    assert all(r.status == TestStatus.FAILED for r in failed_results)


def test_get_metrics(engine, test_cases):
    """Test metrics collection."""
    engine.register_agent("agent1", TestAgent)
    engine.add_test_cases("agent1", test_cases)
    engine.execute_tests()

    metrics = engine.get_metrics("agent1")
    assert metrics["total"] == len(test_cases)
    assert metrics["passed"] == len(test_cases)
    assert metrics["failed"] == 0


def test_execute_tests_no_agents(engine):
    """Test execution with no registered agents."""
    results = engine.execute_tests()
    assert results == {}


def test_execute_tests_empty_agent(engine):
    """Test execution with an agent that has no test cases."""
    engine.register_agent("empty", TestAgent)
    results = engine.execute_tests()
    assert "empty" in results
    assert len(results["empty"]) == 0


def test_execute_tests_with_invalid_agent_ids(engine, test_cases):
    """Test execution with invalid agent IDs."""
    engine.register_agent("agent1", TestAgent)
    engine.add_test_cases("agent1", test_cases)
    
    results = engine.execute_tests(agent_ids=["invalid", "agent1"])
    assert len(results) == 1
    assert "agent1" in results
    assert "invalid" not in results


def test_error_in_add_test_case(engine, test_cases):
    """Test error handling when adding test cases."""
    engine.register_agent("error_add_agent", ErrorInAddTestAgent)

    with pytest.raises(ValueError, match="Error adding test case"):
        engine.add_test_cases("error_add_agent", test_cases)


def test_error_in_validation(engine, test_cases):
    """Test error handling during validation."""
    engine.register_agent("error_validation_agent", ErrorInValidationAgent)

    # Should raise a ValueError when validation fails
    with pytest.raises(ValueError, match="Validation error"):
        engine.add_test_cases("error_validation_agent", test_cases)


def test_error_in_test_execution(engine, test_cases):
    """Test error handling during test execution."""
    engine.register_agent("error_execution_agent", ErrorInExecutionAgent)

    for test_case in test_cases:
        engine.add_test_cases("error_execution_agent", [test_case])

    results = engine.execute_tests(["error_execution_agent"])
    assert "error_execution_agent" in results
    # Should return empty list on error
    assert len(results["error_execution_agent"]) == 0


def test_parallel_execution_with_timeout(engine, test_cases):
    """Test parallel execution with timeout configuration."""
    class SlowAgent(TestAgent):
        def process(self, input_data: Any) -> Dict[str, TestResult]:
            from time import sleep
            sleep(2)  # Simulate slow execution
            return super().process(input_data)
    
    config = {"execution_timeout": 1.0}  # 1 second timeout
    engine.register_agent("slow", SlowAgent, config)
    engine.add_test_cases("slow", test_cases)
    
    results = engine.execute_tests(parallel=True)
    assert "slow" in results
    assert all(r.status == TestStatus.TIMEOUT for r in results["slow"])
