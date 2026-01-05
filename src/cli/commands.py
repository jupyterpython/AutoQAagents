"""Command Line Interface for AutoQA Agents framework."""
import click
from typing import Optional, List
import json
from ..engine.execution_engine import TestExecutionEngine
from ..metadata.config_manager import ConfigManager


@click.group()
def cli():
    """AutoQA Agents CLI tool."""
    pass


@cli.command()
@click.option("--config", "-c", type=click.Path(exists=True),
              help="Path to configuration file")
@click.option("--parallel/--sequential", default=True,
              help="Run tests in parallel or sequential mode")
@click.option("--agent", "-a", multiple=True, help="Specific agents to run")
def run(config: Optional[str], parallel: bool, agent: List[str]) -> None:
    """Run test suite with specified configuration and agents."""
    try:
        engine = TestExecutionEngine()
        if config:
            conf_manager = ConfigManager()
            conf_manager.load_config(config)
            engine.update_config(conf_manager.get_config())

        if agent:
            engine.filter_agents(list(agent))

        results = engine.execute_tests(parallel=parallel)
        if results:
            click.echo(f"Executed {len(results)} tests")
            for result in results:
                click.echo(f"- {result.test_id}: {result.status.name}")
        else:
            click.echo("No tests executed")

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        raise click.Abort()


@cli.command()
@click.option("--format", "-f", type=click.Choice(["text", "json"]),
              default="text", help="Output format")
def list_agents(format: str) -> None:
    """List all registered test agents."""
    try:
        engine = TestExecutionEngine()
        agents = engine.get_registered_agents()
        
        if format == "json":
            click.echo(json.dumps({"agents": agents}))
        else:
            if agents:
                for agent in agents:
                    click.echo(f"- {agent}")
            else:
                click.echo("No agents registered")

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        raise click.Abort()


@cli.command()
@click.option("--name", "-n", required=True, help="Name of the test agent")
@click.option("--type", "-t", required=True,
              type=click.Choice(["unit", "integration"]),
              help="Type of test agent")
@click.option("--config", "-c", type=click.Path(exists=True),
              help="Path to agent configuration file")
def add_agent(name: str, type: str, config: Optional[str] = None) -> None:
    """Register a new test agent."""
    try:
        engine = TestExecutionEngine()
        conf = None
        if config:
            with open(config) as f:
                conf = json.load(f)
        
        if type == "unit":
            from ..agents.unit_test_agent import UnitTestAgent
            engine.register_agent(name, UnitTestAgent, conf)
        else:
            from ..agents.integration_test_agent import IntegrationTestAgent
            engine.register_agent(name, IntegrationTestAgent, conf)
        
        click.echo(f"Successfully registered {type} test agent: {name}")

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        raise click.Abort()


@cli.command()
@click.option("--agent", "-a", required=True, help="Target test agent")
@click.option("--test-id", required=True, help="Unique test identifier")
@click.option("--priority", type=click.Choice(["low", "medium", "high"]),
              default="medium", help="Test priority")
@click.argument("test_data", type=str)
def add_test(agent: str, test_id: str, priority: str, test_data: str) -> None:
    """Add a test case to an agent."""
    try:
        engine = TestExecutionEngine()
        try:
            data = json.loads(test_data)
        except json.JSONDecodeError:
            raise click.BadParameter("Test data must be valid JSON")

        engine.add_test_case(
            agent_id=agent,
            test_id=test_id,
            priority=priority.upper(),
            test_data=data
        )
        click.echo(f"Added test {test_id} to agent {agent}")

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        raise click.Abort()


if __name__ == "__main__":
    cli()
