# AutoQAagents - Core Metadata Agents Framework

A framework for building and managing automated QA agents with metadata tracking capabilities.

## Project Structure

```
AutoQAagents/
├── src/
│   ├── agents/
│   │   └── base_agent.py
│   └── metadata/
│       └── metadata_manager.py
├── tests/
│   ├── test_base_agent.py
│   └── test_metadata_manager.py
├── pyproject.toml
└── README.md
```

## Setup

1. Make sure you have Python 3.9+ installed
2. Install Poetry for dependency management:
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```
3. Install dependencies:
   ```bash
   poetry install
   ```

## Development

- The framework uses Poetry for dependency management
- Code formatting is handled by Black
- Linting is done with Pylint
- Tests are written using pytest

## Core Components

### BaseAgent

The `BaseAgent` class serves as the foundation for all agents in the framework. It provides:
- Configuration management
- Metadata tracking
- Abstract methods for processing and validation

### MetadataManager

The `MetadataManager` class handles metadata operations across agents:
- Add and retrieve metadata for specific agents
- Get all metadata for an agent
- Clear metadata when needed

## Testing

Run tests using pytest:
```bash
poetry run pytest
```
