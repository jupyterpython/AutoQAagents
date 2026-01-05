"""
Base Agent class for the Core Metadata Agents framework.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from src.agents.common import TestCase


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the framework.
    """
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.metadata: Dict[str, Any] = {}
        self.test_cases: List[TestCase] = []  # Test case storage
    
    def add_test_case(self, test_case: TestCase) -> None:
        """
        Add a test case to the agent.
        
        Args:
            test_case: The test case to add
        """
        self.test_cases.append(test_case)

    @abstractmethod
    # pragma: no cover - abstract method that must be implemented by subclasses
    def process(self, input_data: Any) -> Any:
        """
        Process the input data and return results.
        """

    @abstractmethod
    def validate(self, data: Any) -> bool:
        """Check if the data is valid."""
        pass  # pragma: no cover

    def update_metadata(self, key: str, value: Any) -> None:
        """
        Update the agent's metadata.
        """
        self.metadata[key] = value

    def get_metadata(self, key: str) -> Any:
        """
        Retrieve metadata by key.
        """
        return self.metadata.get(key)
