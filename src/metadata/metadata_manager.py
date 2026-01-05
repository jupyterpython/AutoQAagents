"""
Metadata Manager for handling metadata across agents.
"""
from typing import Any, Dict, Optional


class MetadataManager:
    """
    Manages metadata collection, storage, and retrieval across agents.
    """
    def __init__(self):
        self._metadata_store: Dict[str, Dict[str, Any]] = {}

    def add_metadata(self, agent_id: str, key: str, value: Any) -> None:
        """
        Add metadata for a specific agent.
        """
        if agent_id not in self._metadata_store:
            self._metadata_store[agent_id] = {}
        self._metadata_store[agent_id][key] = value

    def get_metadata(self, agent_id: str, key: str) -> Optional[Any]:
        """
        Retrieve metadata for a specific agent.
        """
        return self._metadata_store.get(agent_id, {}).get(key)

    def get_all_metadata(self, agent_id: str) -> Dict[str, Any]:
        """
        Get all metadata for a specific agent.
        """
        return self._metadata_store.get(agent_id, {})

    def clear_metadata(self, agent_id: str) -> None:
        """
        Clear all metadata for a specific agent.
        """
        self._metadata_store.pop(agent_id, None)
