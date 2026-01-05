"""Test suite for CLI commands."""
import json
import pytest
from click.testing import CliRunner
from unittest.mock import patch, MagicMock
from src.cli.commands import run, list_agents, add_test
from src.engine.execution_engine import TestExecutionEngine
from src.metadata.config_manager import ConfigManager
from src.metadata.result_manager import ResultManager


@pytest.fixture
def cli_runner():
    """Create a CLI runner for testing."""
    return CliRunner()


@pytest.fixture
def mock_engine():
    """Create a mock test execution engine."""
    engine = MagicMock(spec=TestExecutionEngine)
    engine.execute_tests.return_value = []
    return engine


@pytest.fixture
def mock_config_manager():
    """Create a mock configuration manager."""
    config = MagicMock(spec=ConfigManager)
    config.config = {"test": "config"}
    return config


@pytest.fixture
def mock_result_manager():
    """Create a mock result manager."""
    manager = MagicMock(spec=ResultManager)
    manager.get_metrics.return_value = {"total": 0, "passed": 0, "failed": 0}
    return manager


def test_run_basic(cli_runner, mock_engine):
    """Test basic run command execution."""
    with patch(
        "src.cli.commands.TestExecutionEngine",
        return_value=mock_engine
    ):
        result = cli_runner.invoke(run)
        assert result.exit_code == 0
        mock_engine.execute_tests.assert_called_once_with(parallel=True)


def test_run_with_config(cli_runner, mock_engine):
    """Test run command with configuration file."""
    with patch(
        "src.cli.commands.TestExecutionEngine",
        return_value=mock_engine
    ):
        result = cli_runner.invoke(run, ["--config", "test_config.json"])
        assert result.exit_code == 0
        mock_engine.execute_tests.assert_called_once_with(parallel=True)


def test_run_command_sequential(cli_runner, mock_engine, mock_result_manager):
    """Test run command in sequential mode."""
    with patch(
        "src.cli.commands.TestExecutionEngine",
        return_value=mock_engine
    ), patch(
        "src.cli.commands.ResultManager",
        return_value=mock_result_manager
    ):
        result = cli_runner.invoke(run, ["--sequential"])
        assert result.exit_code == 0
        mock_engine.execute_tests.assert_called_once_with(parallel=False)


def test_run_command_with_agents(cli_runner, mock_engine, mock_result_manager):
    """Test run command with specific agents."""
    with patch(
        "src.cli.commands.TestExecutionEngine",
        return_value=mock_engine
    ), patch(
        "src.cli.commands.ResultManager",
        return_value=mock_result_manager
    ):
        result = cli_runner.invoke(
            run,
            ["--agent", "agent1", "--agent", "agent2"]
        )
        assert result.exit_code == 0
        mock_engine.filter_agents.assert_called_once_with(["agent1", "agent2"])
        mock_engine.execute_tests.assert_called_once_with(parallel=True)


def test_run_command_error(cli_runner, mock_engine):
    """Test run command error handling."""
    mock_engine.execute_tests.side_effect = Exception("Test error")
    with patch(
        "src.cli.commands.TestExecutionEngine",
        return_value=mock_engine
    ):
        result = cli_runner.invoke(run)
        assert result.exit_code != 0
        assert "Test error" in result.output


def test_list_agents_text(cli_runner, mock_engine):
    """Test list_agents command with text output."""
    mock_engine.get_registered_agents.return_value = ["agent1", "agent2"]
    with patch(
        "src.cli.commands.TestExecutionEngine",
        return_value=mock_engine
    ):
        result = cli_runner.invoke(list_agents)
        assert result.exit_code == 0
        assert "agent1" in result.output
        assert "agent2" in result.output


def test_list_agents_json(cli_runner, mock_engine):
    """Test list_agents command with JSON output."""
    mock_engine.get_registered_agents.return_value = ["agent1", "agent2"]
    with patch("src.cli.commands.TestExecutionEngine", return_value=mock_engine):
        result = cli_runner.invoke(list_agents, ["--format", "json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["agents"] == ["agent1", "agent2"]


def test_list_agents_error(cli_runner, mock_engine):
    """Test list_agents command error handling."""
    mock_engine.get_registered_agents.side_effect = Exception("Test error")
    with patch("src.cli.commands.TestExecutionEngine", return_value=mock_engine):
        result = cli_runner.invoke(list_agents)
        assert result.exit_code != 0
        assert "Test error" in result.output


def test_add_test_basic(cli_runner, mock_engine):
    """Test add_test command basic functionality."""
    test_data = json.dumps({"test": "data"})
    with patch("src.cli.commands.TestExecutionEngine", return_value=mock_engine):
        result = cli_runner.invoke(add_test, [
            "--agent", "test_agent",
            "--test-id", "test1",
            "--priority", "high",
            test_data
        ])
        assert result.exit_code == 0
        mock_engine.add_test_case.assert_called_once_with(
            agent_id="test_agent",
            test_id="test1",
            priority="HIGH",
            test_data={"test": "data"}
        )


def test_add_test_invalid_json(cli_runner, mock_engine):
    """Test add_test command with invalid JSON data."""
    with patch("src.cli.commands.TestExecutionEngine", return_value=mock_engine):
        result = cli_runner.invoke(add_test, [
            "--agent", "test_agent",
            "--test-id", "test1",
            "invalid json"
        ])
        assert result.exit_code != 0
        assert "Test data must be valid JSON" in result.output


def test_add_test_error(cli_runner, mock_engine):
    """Test add_test command error handling."""
    test_data = json.dumps({"test": "data"})
    mock_engine.add_test_case.side_effect = Exception("Test error")
    with patch("src.cli.commands.TestExecutionEngine", return_value=mock_engine):
        result = cli_runner.invoke(add_test, [
            "--agent", "test_agent",
            "--test-id", "test1",
            test_data
        ])
        assert result.exit_code != 0
        assert "Test error" in result.output
