"""
Common utilities and types for QA agents.
"""
from enum import Enum
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


class TestStatus(Enum):
    """Test execution status."""
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"
    NOT_RUN = "not_run"
    TIMEOUT = "timeout"


class TestPriority(Enum):
    """Test priority levels."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class TestResult:
    """Container for test execution results."""
    test_id: str
    status: TestStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    error_message: Optional[str] = None
    stack_trace: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def duration(self) -> float:
        """Calculate test duration in seconds."""
        if not self.end_time:
            return 0.0
        return (self.end_time - self.start_time).total_seconds()


@dataclass
class TestCase:
    """Test case definition."""
    test_id: str
    name: str
    description: Optional[str]
    priority: TestPriority
    tags: List[str]
    parameters: Dict[str, Any]
    dependencies: List[str]
    timeout: float  # seconds
