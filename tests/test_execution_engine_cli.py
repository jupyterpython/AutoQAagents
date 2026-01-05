"""Module for testing CLI changes."""
from unittest.mock import MagicMock
from src.engine.execution_engine import TestExecutionEngine


def test_update_config():
    """Test updating engine configuration."""
    engine = TestExecutionEngine()
    config = {"test": "config"}
    engine.update_config(config)
    assert engine.config == config


def test_filter_agents():
    """Test filtering agents by ID."""
    engine = TestExecutionEngine()
    agent1 = MagicMock()
    agent2 = MagicMock()
    engine.agents = {"agent1": agent1, "agent2": agent2}
    
    engine.filter_agents(["agent1"])
    assert "agent1" in engine.agents
    assert "agent2" not in engine.agents


def test_get_registered_agents():
    """Test getting list of registered agents."""
    engine = TestExecutionEngine()
    agent1 = MagicMock()
    agent2 = MagicMock()
    engine.agents = {"agent1": agent1, "agent2": agent2}
    
    agents = engine.get_registered_agents()
    assert set(agents) == {"agent1", "agent2"}


def test_add_test_case():
    """Test adding a single test case."""
    engine = TestExecutionEngine()
    agent = MagicMock()
    engine.agents = {"test_agent": agent}
    
    engine.add_test_case("test_agent", "test1", "HIGH", {"test": "data"})
    agent.add_test_case.assert_called_once()
