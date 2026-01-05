"""
Tests for the Result Manager.
"""
from datetime import datetime, timedelta

import pytest
from src.metadata.result_manager import ResultManager
from src.agents.common import TestResult, TestStatus


@pytest.fixture
def result_manager():
    """Create a ResultManager instance."""
    return ResultManager()


@pytest.fixture
def test_results():
    """Create a set of test results."""
    start_time = datetime.now()
    return [
        TestResult(
            test_id="test1",
            status=TestStatus.PASSED,
            start_time=start_time,
            end_time=start_time + timedelta(seconds=2)
        ),
        TestResult(
            test_id="test2",
            status=TestStatus.FAILED,
            start_time=start_time + timedelta(seconds=3),
            end_time=start_time + timedelta(seconds=5)
        ),
        TestResult(
            test_id="test3",
            status=TestStatus.ERROR,
            start_time=start_time + timedelta(seconds=6),
            end_time=start_time + timedelta(seconds=7),
            error_message="Test error"
        )
    ]


def test_add_result(result_manager, test_results):
    """Test adding results to the manager."""
    for result in test_results:
        result_manager.add_result("agent1", result)

    assert len(result_manager.results["agent1"]) == len(test_results)
    assert result_manager.metrics["agent1"]["total"] == len(test_results)


def test_get_results_by_agent(result_manager, test_results):
    """Test getting results filtered by agent."""
    # Add results for two different agents
    for result in test_results:
        result_manager.add_result("agent1", result)
        result_manager.add_result("agent2", result)

    agent1_results = result_manager.get_results("agent1")
    assert len(agent1_results) == len(test_results)

    # Test getting results for non-existent agent
    assert result_manager.get_results("agent3") == []


def test_get_results_by_status(result_manager, test_results):
    """Test getting results filtered by status."""
    for result in test_results:
        result_manager.add_result("agent1", result)

    # Get passed results
    passed_results = result_manager.get_results(status=TestStatus.PASSED)
    assert len(passed_results) == 1
    assert all(r.status == TestStatus.PASSED for r in passed_results)

    # Get failed results
    failed_results = result_manager.get_results(status=TestStatus.FAILED)
    assert len(failed_results) == 1
    assert all(r.status == TestStatus.FAILED for r in failed_results)


def test_get_metrics(result_manager, test_results):
    """Test getting metrics."""
    for result in test_results:
        result_manager.add_result("agent1", result)

    metrics = result_manager.get_metrics("agent1")
    assert metrics["total"] == 3
    assert metrics["passed"] == 1
    assert metrics["failed"] == 1
    assert metrics["error"] == 1
    assert metrics["total_duration"] == 5.0  # 2 + 2 + 1 seconds
    assert metrics["average_duration"] == 5.0 / 3


def test_get_aggregated_metrics(result_manager, test_results):
    """Test getting aggregated metrics across agents."""
    # Add same results to two agents
    for result in test_results:
        result_manager.add_result("agent1", result)
        result_manager.add_result("agent2", result)

    metrics = result_manager.get_metrics()
    assert metrics["total"] == 6  # 3 results × 2 agents
    assert metrics["passed"] == 2
    assert metrics["failed"] == 2
    assert metrics["error"] == 2
    assert metrics["total_duration"] == 10.0  # (2 + 2 + 1) × 2 seconds
    assert metrics["average_duration"] == 10.0 / 6


def test_clear_results(result_manager, test_results):
    """Test clearing results."""
    # Add results to two agents
    for result in test_results:
        result_manager.add_result("agent1", result)
        result_manager.add_result("agent2", result)

    # Clear results for one agent
    result_manager.clear_results("agent1")
    assert "agent1" not in result_manager.results
    assert "agent1" not in result_manager.metrics
    assert len(result_manager.results["agent2"]) == len(test_results)

    # Clear all results
    result_manager.clear_results()
    assert len(result_manager.results) == 0
    assert len(result_manager.metrics) == 0


def test_metric_timestamps(result_manager):
    """Test first_run and last_run timestamps in metrics."""
    start_time = datetime.now()

    # Add results in sequence
    result1 = TestResult(
        test_id="test1",
        status=TestStatus.PASSED,
        start_time=start_time,
        end_time=start_time + timedelta(seconds=1)
    )

    result2 = TestResult(
        test_id="test2",
        status=TestStatus.PASSED,
        start_time=start_time + timedelta(seconds=2),
        end_time=start_time + timedelta(seconds=3)
    )

    result_manager.add_result("agent1", result1)
    result_manager.add_result("agent1", result2)

    metrics = result_manager.get_metrics("agent1")
    assert metrics["first_run"] == start_time
    assert metrics["last_run"] == start_time + timedelta(seconds=2)
