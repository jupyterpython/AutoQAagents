"""
Tests for the Base Agent implementation.
"""
from typing import Dict, Any, Optional

import pytest
from src.agents.base_agent import BaseAgent
from src.agents.common import TestCase, TestPriority


class TestAgent(BaseAgent):
    """Test implementation of BaseAgent."""
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.test_cases = []

    def process(self, input_data: Any) -> Dict[str, str]:
        """Process test data."""
        return {"result": "ok"}

    def validate(self, data: Any) -> bool:
        """Validate test data."""
        return True


@pytest.fixture
def agent():
    """Create a test agent."""
    return TestAgent()


def test_base_agent_initialization():
    """Test base agent initialization."""
    agent = TestAgent()
    assert agent.config == {}
    assert agent.metadata == {}

    config = {"test": "value"}
    agent_with_config = TestAgent(config)
    assert agent_with_config.config == config


def test_metadata_operations(agent: TestAgent):
    """Test metadata operations."""
    agent.update_metadata("test", {"key": "value"})
    metadata = agent.get_metadata("test")
    assert metadata == {"key": "value"}


def test_test_cases_append(agent: TestAgent):
    """Test direct test case append."""
    test_case = TestCase(
        test_id="test1",
        name="Test 1",
        description="Test case",
        priority=TestPriority.HIGH,
        tags=["unit"],
        parameters={},
        dependencies=[],
        timeout=30.0
    )
    agent.test_cases.append(test_case)
    assert len(agent.test_cases) == 1
    assert agent.test_cases[0] == test_case
