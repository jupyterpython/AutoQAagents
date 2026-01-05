"""Test configuration for pytest."""
import warnings
import pytest


def pytest_collection_modifyitems(session, config, items):
    """Modify test collection to ignore specific warnings."""
    warnings.filterwarnings(
        "ignore",
        category=pytest.PytestCollectionWarning,
        message=(
            "cannot collect test class .* "
            "because it has a __init__ constructor"
        )
    )
    warnings.filterwarnings(
        "ignore",
        category=pytest.PytestCollectionWarning,
        message=(
            "cannot collect test class .* "
            "because it has a __new__ constructor"
        )
    )
