"""
Test Execution Engine for orchestrating test execution across agents.
"""
from typing import Dict, List, Optional, Type, Any
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from datetime import datetime
import logging

from src.agents.base_agent import BaseAgent
from src.agents.common import TestCase, TestStatus, TestResult
from src.metadata.result_manager import ResultManager
from src.metadata.config_manager import ConfigManager


class TestExecutionEngine:
    """
    Orchestrates test execution across different types of agents.

    The engine handles test execution, agent management, and configuration.
    """

    def __init__(self):
        """Initialize the test execution engine."""
        self.agents = {}
        self._config = {}
        self.logger = logging.getLogger(__name__)
        self.result_manager = ResultManager()

    def update_config(self, config: Dict[str, Any]) -> None:
        """Update the engine configuration."""
        self._config = config

    def get_config(self) -> Dict[str, Any]:
        """Get the current engine configuration."""
        return self._config

    def filter_agents(self, agent_ids: List[str]) -> None:
        """Filter agents to only include specified IDs."""
        self.agents = {
            agent_id: agent
            for agent_id, agent in self.agents.items()
            if agent_id in agent_ids
        }

    def get_registered_agents(self) -> List[str]:
        """Get list of registered agent IDs."""
        return list(self.agents.keys())

    def add_test_case(
        self,
        agent_id: str,
        test_id: str,
        priority: str,
        test_data: Dict[str, Any]
    ) -> None:
        """Add a single test case to an agent."""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not found")

        # Convert priority string to enum
        priority_enum = TestPriority(priority.lower()) if isinstance(priority, str) else priority

        test_case = TestCase(
            test_id=test_id,
            name=f"Test {test_id}",
            description=f"Test case {test_id} with priority {priority}",
            priority=priority_enum,
            tags=["manual"],
            parameters=test_data,
            dependencies=[],
            timeout=30.0
        )
        self.agents[agent_id].add_test_case(test_case)

    def __init__(
        self,
        config_manager: Optional[ConfigManager] = None,
        result_manager: Optional[ResultManager] = None
    ):
        """
        Initialize TestExecutionEngine with default configuration.
        """
        self.config_manager = config_manager or ConfigManager()
        self.result_manager = result_manager or ResultManager()
        self.agents: Dict[str, BaseAgent] = {}

        # Configure logging
        logging_config = self.config_manager.get_config("logging")
        logging.basicConfig(
            filename=logging_config.get("file"),
            level=getattr(logging, logging_config.get("level", "INFO")),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

    def register_agent(
        self, agent_id: str, agent_class: Type[BaseAgent],
        config: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Register an agent with the engine.

        Args:
            agent_id: Unique identifier for the agent
            agent_class: Agent class to instantiate
            config: Optional agent-specific configuration

        Raises:
            TypeError: If agent_class is not a subclass of BaseAgent
        """
        is_valid = (
            isinstance(agent_class, type) and
            issubclass(agent_class, BaseAgent)
        )
        if not is_valid:
            raise TypeError("Agent class must be a subclass of BaseAgent")

        if agent_id in self.agents:
            msg = f"Agent {agent_id} already registered, replacing"
            self.logger.warning(msg)

        try:
            agent = agent_class(config)
            self.agents[agent_id] = agent
            self.logger.info("Registered agent %s", agent_id)
        except Exception as err:
            self.logger.error("Failed to register agent %s: %s", agent_id, err)
            raise

    def add_test_cases(
        self, agent_id: str, test_cases: List[TestCase]
    ) -> None:
        """
        Add test cases to an agent.

        Args:
            agent_id: ID of the agent to add tests to
            test_cases: List of test cases to add

        Raises:
            KeyError: If agent_id is not registered
        """
        if agent_id not in self.agents:
            raise KeyError(f"Agent {agent_id} not registered")

        agent = self.agents[agent_id]
        for test_case in test_cases:
            try:
                if agent.validate(test_case):
                    agent.add_test_case(test_case)
                    self.logger.debug(
                        "Added test %s to agent %s",
                        test_case.test_id, agent_id
                    )
                else:
                    self.logger.warning(
                        "Test %s validation failed",
                        test_case.test_id
                    )
            except Exception as err:
                # pragma: no cover - this is a fallback error handler
                self.logger.error(
                    "Failed to add test %s: %s",
                    test_case.test_id, err
                )
                raise

    def execute_tests(
        self,
        agent_ids: Optional[List[str]] = None,
        parallel: Optional[bool] = None
    ) -> Dict[str, List[TestResult]]:
        """
        Execute tests for specified agents.

        Args:
            agent_ids: Optional list of agent IDs to execute
            parallel: Optional override for parallel execution

        Returns:
            Dictionary mapping agent IDs to their test results
        """
        execute_parallel = (
            parallel if parallel is not None
            else self.config_manager.get_config("parallel_execution")
        )

        if agent_ids:
            target_agents = {}
            for agent_id in agent_ids:
                if agent_id in self.agents:
                    target_agents[agent_id] = self.agents[agent_id]
                else:
                    self.logger.warning(
                        "Skipping unknown agent %s",
                        agent_id
                    )
        else:
            target_agents = self.agents

        if not target_agents:
            self.logger.warning("No agents to execute")
            return {}

        self.logger.info(
            "Starting test execution for %d agents",
            len(target_agents)
        )

        if execute_parallel:
            return self._execute_parallel(target_agents)
        return self._execute_sequential(target_agents)

    def get_results(
        self, agent_id: Optional[str] = None,
        status: Optional[TestStatus] = None
    ) -> List[TestResult]:
        """
        Get test results from the result manager.

        Args:
            agent_id: Optional agent ID to filter by
            status: Optional test status to filter by

        Returns:
            List of matching test results
        """
        return self.result_manager.get_results(agent_id, status)

    def get_metrics(self, agent_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get execution metrics from the result manager.

        Args:
            agent_id: Optional agent ID to filter by

        Returns:
            Dictionary of metrics
        """
        return self.result_manager.get_metrics(agent_id)

    def _execute_sequential(
        self, target_agents: Dict[str, BaseAgent]
    ) -> Dict[str, List[TestResult]]:
        """
        Execute tests sequentially.

        Args:
            target_agents: Dictionary of agents to execute

        Returns:
            Dictionary mapping agent IDs to their test results
        """
        results = {}
        for agent_id, agent in target_agents.items():
            try:
                self.logger.info("Executing tests for agent %s", agent_id)
                agent_results = agent.process({})

                for result in agent_results.values():
                    self.result_manager.add_result(agent_id, result)

                results[agent_id] = list(agent_results.values())
                self.logger.info(
                    "Completed %d tests for agent %s",
                    len(agent_results), agent_id
                )
            except Exception as err:
                self.logger.error(
                    "Error executing agent %s: %s",
                    agent_id,
                    err
                )
                results[agent_id] = []

        return results

    def _execute_parallel(
        self, target_agents: Dict[str, BaseAgent]
    ) -> Dict[str, List[TestResult]]:
        """
        Execute tests in parallel.

        Args:
            target_agents: Dictionary of agents to execute

        Returns:
            Dictionary mapping agent IDs to their test results
        """
        results: Dict[str, List[TestResult]] = {}

        def execute_agent(agent_id: str, agent: BaseAgent) -> None:
            """Execute tests for a single agent."""
            try:
                self.logger.info("Executing tests for agent %s", agent_id)
                timeout = agent.config.get("execution_timeout", None)
                if timeout:
                    try:
                        with ThreadPoolExecutor() as inner_executor:
                            future = inner_executor.submit(agent.process, {})
                            agent_results = future.result(timeout=timeout)
                    except TimeoutError:
                        self.logger.error(
                            "Agent %s execution timed out after %s seconds",
                            agent_id, timeout
                        )
                        error_msg = f"Test timed out after {timeout}s"
                        agent_results = {
                            tc.test_id: TestResult(
                                test_id=tc.test_id,
                                status=TestStatus.TIMEOUT,
                                start_time=datetime.now(),
                                error_message=error_msg
                            )
                            for tc in agent.test_cases
                        }
                else:
                    agent_results = agent.process({})

                for result in agent_results.values():
                    self.result_manager.add_result(agent_id, result)

                results[agent_id] = list(agent_results.values())
                self.logger.info(
                    "Completed %d tests for agent %s",
                    len(agent_results), agent_id
                )
            except Exception as err:
                self.logger.error(
                    "Error executing agent %s: %s",
                    agent_id,
                    err
                )
                results[agent_id] = []

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(execute_agent, agent_id, agent)
                for agent_id, agent in target_agents.items()
            ]
            # Wait for all futures to complete
            for future in futures:
                future.result()

        return results
