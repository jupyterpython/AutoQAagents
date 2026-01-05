"""
Tests for the Metadata Manager implementation.
"""
from src.metadata.metadata_manager import MetadataManager


def test_metadata_manager_initialization():
    """Test the initialization of MetadataManager."""
    manager = MetadataManager()
    assert isinstance(manager._metadata_store, dict)
    assert len(manager._metadata_store) == 0


def test_add_and_get_metadata():
    """Test adding and retrieving metadata."""
    manager = MetadataManager()

    # Test adding metadata
    manager.add_metadata("agent1", "key1", "value1")
    assert manager.get_metadata("agent1", "key1") == "value1"

    # Test getting non-existent metadata
    assert manager.get_metadata("agent1", "non_existent") is None
    assert manager.get_metadata("non_existent_agent", "key1") is None


def test_get_all_metadata():
    """Test retrieving all metadata for an agent."""
    manager = MetadataManager()

    # Add multiple metadata entries
    manager.add_metadata("agent1", "key1", "value1")
    manager.add_metadata("agent1", "key2", "value2")

    all_metadata = manager.get_all_metadata("agent1")
    assert len(all_metadata) == 2
    assert all_metadata["key1"] == "value1"
    assert all_metadata["key2"] == "value2"


def test_clear_metadata():
    """Test clearing metadata for an agent."""
    manager = MetadataManager()

    # Add metadata and then clear it
    manager.add_metadata("agent1", "key1", "value1")
    manager.clear_metadata("agent1")

    assert manager.get_all_metadata("agent1") == {}
