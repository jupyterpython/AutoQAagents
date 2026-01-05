"""
Unit Test Agent for executing and managing unit tests.
"""
from typing import Any, Dict, List, Optional
from datetime import datetime

from src.agents.base_agent import BaseAgent
from src.agents.common import TestCase, TestResult, TestStatus
from src.agents.error_utils import format_exception


class UnitTestAgent(BaseAgent):
    """Agent responsible for executing and managing unit tests."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.test_cases: List[TestCase] = []
        self.results: Dict[str, TestResult] = {}

    def add_test_case(self, test_case: TestCase) -> None:
        """Add a test case to the agent's test suite."""
        self.test_cases.append(test_case)
        self.update_metadata(f"test_case_{test_case.test_id}", {
            "added": datetime.now().isoformat(),
            "status": TestStatus.NOT_RUN
        })

    def process(self, input_data: Any) -> Dict[str, TestResult]:
        """
        Execute test cases and return results.

        Args:
            input_data: Test execution context or parameters

        Returns:
            Dict mapping test IDs to their results
        """
        if not isinstance(input_data, dict):
            raise ValueError(
                "Input data must be a dictionary of test parameters"
            )

        for test_case in self.test_cases:
            start_time = datetime.now()
            try:
                self._execute_test(test_case, input_data)
                self.results[test_case.test_id] = TestResult(
                    test_id=test_case.test_id,
                    status=TestStatus.PASSED,
                    start_time=start_time,
                    end_time=datetime.now()
                )
            # Framework needs to handle all exceptions
            except Exception as err:
                error_msg, stack_trace = format_exception(err)
                self.results[test_case.test_id] = TestResult(
                    test_id=test_case.test_id,
                    status=TestStatus.ERROR,
                    start_time=start_time,
                    end_time=datetime.now(),
                    error_message=error_msg,
                    stack_trace=stack_trace
                )

        return self.results

    def validate(self, data: Any) -> bool:
        """
        Validate test case data.

        Args:
            data: Test case or test parameters to validate

        Returns:
            bool: True if valid, False otherwise
        """
        if not isinstance(data, (TestCase, dict)):
            return False

        if isinstance(data, TestCase):
            return (
                bool(data.test_id)
                and bool(data.name)
                and isinstance(data.timeout, (int, float))
                and data.timeout > 0
            )

        return True

    def _execute_test(
        self, test_case: TestCase, context: Dict[str, Any]
    ) -> None:
        """
        Execute a single test case.

        Args:
            test_case: The test case to execute
            context: Test execution context

        Raises:
            Exception: If test execution fails
        """
        # Update metadata before execution
        self.update_metadata(f"test_execution_{test_case.test_id}", {
            "started": datetime.now().isoformat(),
            "context": context
        })

        try:
            # Execute test logic here
            if "mock_error" in test_case.parameters:
                error_type = test_case.parameters.get(
                    "mock_error_type", "ValueError"
                )
                error_msg = test_case.parameters.get(
                    "mock_error_message", "Test failed"
                )
                
                if error_type == "TypeError":
                    raise TypeError(error_msg)
                elif error_type == "AssertionError":
                    raise AssertionError(error_msg)
                elif error_type == "ValueError":
                    raise ValueError(error_msg)
                else:
                    raise Exception(error_msg)
            
            # Update metadata with successful execution
            self.update_metadata(f"test_execution_{test_case.test_id}", {
                "start": datetime.now().isoformat(),
                "success": True
            })
        except (TypeError, ValueError, AssertionError) as err:
            # Common test failure exceptions
            self.update_metadata(f"test_execution_{test_case.test_id}", {
                "error": str(err),
                "stack_trace": err.__traceback__,
                "error_type": err.__class__.__name__
            })
            raise
        except Exception as err:
            # Need to handle unexpected errors too, but with different metadata
            self.update_metadata(f"test_execution_{test_case.test_id}", {
                "error": str(err),
                "stack_trace": err.__traceback__,
                "error_type": err.__class__.__name__,
                "unexpected_error": True
            })
            raise
