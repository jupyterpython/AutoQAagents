"""
Result Manager for handling test results and metrics.
"""
from typing import Dict, List, Optional, Any
from collections import defaultdict
from src.agents.common import TestResult, TestStatus


class ResultManager:
    """Manages test results and provides metrics and reporting capabilities."""

    def __init__(self):
        """Initialize ResultManager."""
        self.results: Dict[str, List[TestResult]] = defaultdict(list)
        self.metrics: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "error": 0,
            "skipped": 0,
            "not_run": 0,
            "total_duration": 0.0,
            "average_duration": 0.0,
            "first_run": None,
            "last_run": None
        })

    def add_result(self, agent_id: str, result: TestResult) -> None:
        """
        Add a test result for an agent.

        Args:
            agent_id: ID of the agent that produced the result
            result: The test result to add
        """
        self.results[agent_id].append(result)
        self._update_metrics(agent_id, result)

    def get_results(
        self, agent_id: Optional[str] = None,
        status: Optional[TestStatus] = None
    ) -> List[TestResult]:
        """
        Get test results, optionally filtered by agent and status.

        Args:
            agent_id: Optional agent ID to filter by
            status: Optional test status to filter by

        Returns:
            List of matching test results
        """
        if agent_id and agent_id not in self.results:
            return []

        results = (
            self.results[agent_id] if agent_id
            else [r for rs in self.results.values() for r in rs]
        )

        if status:
            results = [r for r in results if r.status == status]

        return results

    def get_metrics(self, agent_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get metrics for all agents or a specific agent.

        Args:
            agent_id: Optional agent ID to get metrics for

        Returns:
            Dictionary of metrics
        """
        if agent_id:
            return (
                self.metrics[agent_id]
                if agent_id in self.metrics
                else self._empty_metrics()
            )

        # Aggregate metrics across all agents
        total_metrics = self._empty_metrics()
        for metrics in self.metrics.values():
            self._aggregate_metrics(total_metrics, metrics)

        if total_metrics["total"] > 0:
            total_metrics["average_duration"] = (
                total_metrics["total_duration"] / total_metrics["total"]
            )

        return total_metrics

    def clear_results(self, agent_id: Optional[str] = None) -> None:
        """
        Clear results for an agent or all agents.

        Args:
            agent_id: Optional agent ID to clear results for
        """
        if agent_id:
            self.results.pop(agent_id, None)
            self.metrics.pop(agent_id, None)
        else:
            self.results.clear()
            self.metrics.clear()

    def _update_metrics(self, agent_id: str, result: TestResult) -> None:
        """
        Update metrics for an agent based on a test result.

        Args:
            agent_id: ID of the agent
            result: Test result to update metrics with
        """
        metrics = self.metrics[agent_id]
        metrics["total"] += 1
        metrics[result.status.value] += 1

        duration = result.duration()
        metrics["total_duration"] += duration
        metrics["average_duration"] = (
            metrics["total_duration"] / metrics["total"]
        )

        first_run = metrics["first_run"]
        if not first_run or result.start_time < first_run:
            metrics["first_run"] = result.start_time

        if not metrics["last_run"] or result.start_time > metrics["last_run"]:
            metrics["last_run"] = result.start_time

    def _empty_metrics(self) -> Dict[str, Any]:
        """
        Create an empty metrics dictionary.

        Returns:
            Empty metrics dictionary
        """
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "error": 0,
            "skipped": 0,
            "not_run": 0,
            "total_duration": 0.0,
            "average_duration": 0.0,
            "first_run": None,
            "last_run": None
        }

    def _aggregate_metrics(
        self, target: Dict[str, Any], source: Dict[str, Any]
    ) -> None:
        """
        Aggregate metrics from source into target.

        Args:
            target: Target metrics dictionary
            source: Source metrics dictionary to aggregate from
        """
        keys = ["total", "passed", "failed", "error", "skipped", "not_run"]
        for key in keys:
            target[key] += source[key]

        target["total_duration"] += source["total_duration"]

        if (source["first_run"] and
            (not target["first_run"] or
             source["first_run"] < target["first_run"])):
            target["first_run"] = source["first_run"]

        if (source["last_run"] and
            (not target["last_run"] or
             source["last_run"] > target["last_run"])):
            target["last_run"] = source["last_run"]
