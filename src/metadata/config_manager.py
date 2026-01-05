"""
Configuration Manager for handling test and agent configurations.
"""
from typing import Any, Dict, Optional
from pathlib import Path
import json
import os
from copy import deepcopy


class ConfigManager:
    """Manages configuration for agents and test execution."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize ConfigManager.

        Args:
            config_path: Optional path to configuration file
        """
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self._defaults: Dict[str, Any] = {
            "test_timeout": 30.0,
            "retry_count": 3,
            "parallel_execution": False,
            "reporting": {
                "enabled": True,
                "format": "json",
                "output_dir": "reports"
            },
            "logging": {
                "level": "INFO",
                "file": "qa_agents.log"
            },
            "environments": {
                "default": {
                    "type": "local"
                }
            }
        }

        if config_path:
            self.load_config(config_path)
        # pragma: no cover - default path tested through other methods
        else:
            self._config = deepcopy(self._defaults)

    def load_config(self, config_path: str) -> None:
        """
        Load configuration from file.

        Args:
            config_path: Path to configuration file

        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If config file is invalid
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")

        try:
            with open(config_path, 'r', encoding='utf-8') as config_file:
                loaded_config = json.load(config_file)

            # Merge with defaults
            self._config = deepcopy(self._defaults)
            self._merge_configs(self._config, loaded_config)
            self.config_path = config_path
        except json.JSONDecodeError as err:
            raise ValueError(f"Invalid config file: {err}") from err

    def save_config(self, config_path: Optional[str] = None) -> None:
        """
        Save current configuration to file.

        Args:
            config_path: Optional path to save config to

        Raises:
            ValueError: If no config path specified
        """
        save_path = config_path or self.config_path
        if not save_path:
            raise ValueError("No config path specified")

        # Create directory if it doesn't exist
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)

        with open(save_path, 'w', encoding='utf-8') as config_file:
            json.dump(self._config, config_file, indent=2)

    def get_config(self, path: Optional[str] = None) -> Any:
        """
        Get configuration value by dot-notation path.

        Args:
            path: Optional dot-notation path to config value

        Returns:
            Configuration value or entire config if no path

        Examples:
            >>> cm.get_config("logging.level")
            'INFO'
            >>> cm.get_config("environments.default")
            {'type': 'local'}
        """
        if not path:
            return deepcopy(self._config)

        value = self._config
        for key in path.split('.'):
            try:
                value = value[key]
            except (KeyError, TypeError):
                return None

        return deepcopy(value)

    def set_config(self, path: str, value: Any) -> None:
        """
        Set configuration value by dot-notation path.

        Args:
            path: Dot-notation path to config value
            value: Value to set

        Examples:
            >>> cm.set_config("logging.level", "DEBUG")
            >>> cm.set_config("environments.staging.type", "remote")
        """
        keys = path.split('.')
        current = self._config

        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in current or not isinstance(current[key], dict):
                current[key] = {}
            current = current[key]

        # Set the value
        current[keys[-1]] = value

    def reset_config(self) -> None:
        """Reset configuration to defaults."""
        self._config = deepcopy(self._defaults)
        self.config_path = None

    def _merge_configs(
        self,
        target: Dict[str, Any],
        source: Dict[str, Any]
    ) -> None:
        """
        Recursively merge source config into target config.

        Args:
            target: Target configuration dictionary
            source: Source configuration dictionary
        """
        for key, value in source.items():
            is_dict = (
                key in target and
                isinstance(target[key], dict) and
                isinstance(value, dict)
            )
            if is_dict:
                self._merge_configs(target[key], value)
            else:
                target[key] = deepcopy(value)
