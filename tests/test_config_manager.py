"""
Tests for the Configuration Manager.
"""
import os
import json
import tempfile
import pytest
from src.metadata.config_manager import ConfigManager


@pytest.fixture
def config_manager():
    """Create a ConfigManager instance with default configuration."""
    return ConfigManager()


@pytest.fixture
def temp_config_file():
    """Create a temporary config file for testing."""
    test_config = {
        "test_timeout": 60.0,
        "environments": {
            "staging": {
                "type": "remote",
                "host": "test.example.com"
            }
        }
    }

    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        json.dump(test_config, f)
        temp_file = f.name

    yield temp_file

    # Cleanup
    os.unlink(temp_file)


def test_default_config():
    """Test default configuration."""
    config = ConfigManager()
    assert config._config == config._defaults


def test_init_without_config_path():
    """Test initialization without config path."""
    config = ConfigManager(None)
    assert config._config == config._defaults


def test_load_config(config_manager, temp_config_file):
    """Test loading configuration from file."""
    config_manager.load_config(temp_config_file)

    # Check merged values
    assert config_manager.get_config("test_timeout") == 60.0
    assert config_manager.get_config("environments.staging.type") == "remote"
    staging_host = config_manager.get_config("environments.staging.host")
    assert staging_host == "test.example.com"

    # Check default values are preserved
    assert config_manager.get_config("retry_count") == 3
    assert config_manager.get_config("environments.default.type") == "local"


def test_save_config(config_manager):
    """Test saving configuration to file."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        temp_file = f.name

    try:
        config_manager.set_config("test_timeout", 45.0)
        config_manager.save_config(temp_file)

        # Load the saved config and verify
        with open(temp_file, 'r') as f:
            saved_config = json.load(f)

        assert saved_config["test_timeout"] == 45.0
    finally:
        os.unlink(temp_file)


def test_get_config_path(config_manager):
    """Test getting config values using dot notation."""
    assert config_manager.get_config("logging.level") == "INFO"
    assert config_manager.get_config("reporting.format") == "json"
    assert config_manager.get_config("nonexistent.path") is None


def test_set_config_path(config_manager):
    """Test setting config values using dot notation."""
    # Set nested value
    config_manager.set_config("environments.prod.type", "remote")
    config_manager.set_config("environments.prod.host", "prod.example.com")

    assert config_manager.get_config("environments.prod.type") == "remote"
    prod_host = config_manager.get_config("environments.prod.host")
    assert prod_host == "prod.example.com"


def test_reset_config(config_manager):
    """Test resetting configuration to defaults."""
    # Modify configuration
    config_manager.set_config("test_timeout", 60.0)
    config_manager.set_config("new_setting", "value")

    # Reset configuration
    config_manager.reset_config()

    config = config_manager.get_config()
    assert config["test_timeout"] == 30.0  # Default value
    assert "new_setting" not in config


def test_invalid_config_file(config_manager):
    """Test loading invalid configuration file."""
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("invalid json")
        temp_file = f.name

    try:
        with pytest.raises(ValueError):
            config_manager.load_config(temp_file)
    finally:
        os.unlink(temp_file)


def test_nonexistent_config_file(config_manager):
    """Test loading non-existent configuration file."""
    with pytest.raises(FileNotFoundError):
        config_manager.load_config("nonexistent.json")


def test_save_config_no_path(config_manager):
    """Test saving config without specifying path."""
    with pytest.raises(ValueError):
        config_manager.save_config()


def test_deep_merge(config_manager, temp_config_file):
    """Test deep merging of configuration dictionaries."""
    # Create a config with nested structure
    test_config = {
        "reporting": {
            "format": "xml",
            "new_option": "value"
        }
    }

    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        json.dump(test_config, f)
        temp_file = f.name

    try:
        config_manager.load_config(temp_file)

        # Check that new values are merged
        assert config_manager.get_config("reporting.format") == "xml"
        assert config_manager.get_config("reporting.new_option") == "value"

        # Check that other values are preserved
        assert config_manager.get_config("reporting.enabled") is True
        assert config_manager.get_config("reporting.output_dir") == "reports"
    finally:
        os.unlink(temp_file)
