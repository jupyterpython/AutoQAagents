"""
Tests for the Integration Test Agent.
"""
import pytest
from src.agents.common import TestCase, TestPriority, TestStatus
from src.agents.integration_test_agent import IntegrationTestAgent


@pytest.fixture
def agent():
    """Create an IntegrationTestAgent instance."""
    return IntegrationTestAgent({"test_mode": True})


@pytest.fixture
def test_cases():
    """Create a set of test cases with dependencies."""
    return [
        TestCase(
            test_id="test1",
            name="Base Test",
            description="No dependencies",
            priority=TestPriority.HIGH,
            tags=["integration"],
            parameters={},
            dependencies=[],
            timeout=30.0
        ),
        TestCase(
            test_id="test2",
            name="Dependent Test",
            description="Depends on test1",
            priority=TestPriority.MEDIUM,
            tags=["integration"],
            parameters={},
            dependencies=["test1"],
            timeout=30.0
        ),
        TestCase(
            test_id="test3",
            name="Complex Test",
            description="Depends on test1 and test2",
            priority=TestPriority.LOW,
            tags=["integration"],
            parameters={},
            dependencies=["test1", "test2"],
            timeout=30.0
        )
    ]


def test_add_test_cases(agent, test_cases):
    """Test adding test cases to the agent."""
    for test_case in test_cases:
        agent.add_test_case(test_case)

    assert len(agent.test_cases) == len(test_cases)

    # Verify metadata
    for test_case in test_cases:
        metadata = agent.get_metadata(f"test_case_{test_case.test_id}")
        assert metadata is not None
        assert "added" in metadata
        assert metadata["status"] == TestStatus.NOT_RUN
        assert metadata["dependencies"] == test_case.dependencies


def test_execution_order(agent, test_cases):
    """Test that tests are executed in dependency order."""
    for test_case in test_cases:
        agent.add_test_case(test_case)

    ordered = agent._get_execution_order()
    order_ids = [tc.test_id for tc in ordered]

    # test1 should be first as it has no dependencies
    assert order_ids[0] == "test1"
    # test2 should be after test1
    assert order_ids.index("test2") > order_ids.index("test1")
    # test3 should be after both test1 and test2
    assert order_ids.index("test3") > order_ids.index("test1")
    assert order_ids.index("test3") > order_ids.index("test2")


def test_circular_dependency_detection(agent):
    """Test detection of circular dependencies."""
    test1 = TestCase(
        test_id="test1",
        name="Test 1",
        description="Test 1",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=["test2"],
        timeout=30.0
    )

    test2 = TestCase(
        test_id="test2",
        name="Test 2",
        description="Test 2",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=["test1"],
        timeout=30.0
    )

    agent.add_test_case(test1)
    agent.add_test_case(test2)

    # Should raise RuntimeError when detecting circular dependency
    with pytest.raises(RuntimeError):
        agent._get_execution_order()

    # Test normal circular dependency
    test1 = TestCase(
        test_id="circular1",
        name="Circular Test 1",
        description="Part of circular dependency",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=["circular2"],
        timeout=30.0
    )

    test2 = TestCase(
        test_id="circular2",
        name="Circular Test 2",
        description="Part of circular dependency",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=["circular1"],
        timeout=30.0
    )

    agent.add_test_case(test1)
    agent.add_test_case(test2)

    # Validation should fail
    assert not agent.validate(test1)
    assert not agent.validate(test2)

    # Execution should raise error
    with pytest.raises(RuntimeError) as exc:
        agent._get_execution_order()
    assert "Circular dependency" in str(exc.value)


def test_missing_dependency_handling(agent, test_cases):
    """Test handling of missing dependencies during execution."""
    # Add test with missing dependency
    test_with_missing = TestCase(
        test_id="test_missing",
        name="Missing Dependency Test",
        description="Has missing dependency",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=["nonexistent"],
        timeout=30.0
    )

    agent.add_test_case(test_with_missing)

    # Validation should pass (we don't validate dependency existence)
    assert agent.validate(test_with_missing)

    # But execution should handle the missing dependency
    results = agent.process({})
    assert test_with_missing.test_id in results
    result = results[test_with_missing.test_id]
    assert result.status == TestStatus.ERROR
    assert "Dependencies not executed" in result.error_message


def test_invalid_input_handling(agent, test_cases):
    """Test handling of invalid input data."""
    agent.add_test_case(test_cases[0])

    # Test with non-dict input
    with pytest.raises(ValueError) as exc:
        agent.process("invalid")
    assert "must be a dictionary" in str(exc.value)

    # Test with None input
    with pytest.raises(ValueError) as exc:
        agent.process(None)
    assert "must be a dictionary" in str(exc.value)


def test_execution_metadata_tracking(agent, test_cases):
    """Test execution metadata tracking."""
    agent.add_test_case(test_cases[0])
    agent.process({})

    # Verify execution metadata
    metadata = agent.get_metadata(f"test_execution_{test_cases[0].test_id}")
    assert metadata is not None
    assert "started" in metadata
    assert "context" in metadata


def test_validation_error_cases(agent):
    """Test various validation error cases."""
    # Test with invalid test case (no timeout)
    invalid_test = TestCase(
        test_id="invalid",
        name="Invalid Test",
        description="Invalid test case",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=[],
        timeout=-1  # Invalid timeout
    )
    assert not agent.validate(invalid_test)

    # Test with non-TestCase object
    assert not agent.validate("not a test case")
    assert not agent.validate(None)

    # Test with empty test ID
    invalid_test = TestCase(
        test_id="",  # Empty ID
        name="Invalid Test",
        description="Invalid test case",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )
    assert not agent.validate(invalid_test)


def test_recovery_after_failure(agent, test_cases):
    """Test recovery behavior after test failures."""
    for test_case in test_cases:
        agent.add_test_case(test_case)

    # First execution fails
    agent.process({})
    initial_executed = len(agent._executed_dependencies)

    # Second execution should start fresh
    results2 = agent.process({})
    assert len(agent._executed_dependencies) <= initial_executed
    assert all(r.status == TestStatus.PASSED for r in results2.values())


def test_complex_dependency_resolution(agent):
    """Test resolution of complex dependency chains."""
    # Create a more complex dependency chain
    test_cases = [
        TestCase(
            test_id=f"test{i}",
            name=f"Test {i}",
            description=f"Test case {i}",
            priority=TestPriority.HIGH,
            tags=["integration"],
            parameters={},
            dependencies=[  # Each test depends on all previous tests
                f"test{j}" for j in range(i)
            ],
            timeout=30.0
        )
        for i in range(5)  # Create 5 tests with increasing dependencies
    ]

    for test_case in test_cases:
        agent.add_test_case(test_case)

    # Verify execution order maintains dependencies
    ordered = agent._get_execution_order()
    order_ids = [tc.test_id for tc in ordered]

    for i in range(1, 5):
        for j in range(i):
            assert order_ids.index(f"test{i}") > order_ids.index(f"test{j}")


def test_execution_error_handling(agent):
    """Test various execution error cases."""
    class FailingTestCase(TestCase):
        def __init__(self, error_type, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.error_type = error_type

    # Test TypeError handling
    test1 = FailingTestCase(
        TypeError,
        test_id="error1",
        name="Error Test 1",
        description="Raises TypeError",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )
    agent.add_test_case(test1)
    
    results = agent.process({})
    assert results["error1"].status == TestStatus.ERROR
    metadata = agent.get_metadata("test_execution_error1")
    assert "TypeError" in metadata["error_type"]

    # Test unexpected error handling
    test2 = FailingTestCase(
        RuntimeError,
        test_id="error2",
        name="Error Test 2",
        description="Raises RuntimeError",
        priority=TestPriority.HIGH,
        tags=["integration"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )
    agent.test_cases = []  # Clear previous tests
    agent.add_test_case(test2)
    
    results = agent.process({})
    metadata = agent.get_metadata("test_execution_error2")
    assert results["error2"].status == TestStatus.ERROR
    assert metadata["unexpected_error"] is True
