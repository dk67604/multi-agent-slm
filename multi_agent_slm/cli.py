"""Rich CLI for multi-agent SLM system."""

import asyncio
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm

from .client import setup_openai_client
from .agents.airline_agents import main as airline_main

app = typer.Typer(help="Multi-Agent Small Language Model System")
console = Console()


@app.command()
def examples():
    """List available examples."""
    
    # Create a table for examples
    table = Table(title="Available Examples")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Description", style="magenta")
    table.add_column("Status", style="green")
    
    # Add examples
    table.add_row(
        "Airline Agents", 
        "Customer service system with FAQ and seat booking agents",
        "✅ Ready"
    )
    
    
    console.print(table)
    
    # Show usage instructions
    console.print("\n[yellow]Usage:[/yellow]")
    console.print("  [green]python -m multi_agent_slm.cli run airline --interactive[/green]")


@app.command()
def run(
    example: str = typer.Argument(..., help="Example to run"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Run in interactive mode"),
    config: Optional[str] = typer.Option("config.yaml", "--config", "-c", help="Config file path")
):
    """Run an example."""
    
    if example.lower() == "airline":
        console.print(Panel(
            "🛫 [bold blue]Airline Customer Service System[/bold blue]\n\n"
            "This example demonstrates a multi-agent system with:\n"
            "• FAQ Agent - Answers common questions\n"
            "• Seat Booking Agent - Handles seat changes\n"
            "• Triage Agent - Routes requests to appropriate agents",
            title="Example: Airline Agents",
            border_style="blue"
        ))
        
        if interactive:
            console.print("\n[yellow]Starting interactive mode...[/yellow]")
            # Setup OpenAI client
            setup_openai_client(config)
            # Run the airline agents
            asyncio.run(airline_main())
        else:
            console.print("\n[yellow]To run interactively:[/yellow]")
            console.print("  [green]python -m multi_agent_slm.cli run airline --interactive[/green]")
    else:
        console.print(f"[red]Unknown example: {example}[/red]")
        console.print("Available examples: airline")
        raise typer.Exit(1)


@app.command()
def config(
    path: str = typer.Argument("config.yaml", help="Config file path"),
    show: bool = typer.Option(False, "--show", "-s", help="Show current config")
):
    """Manage configuration."""
    
    if show:
        try:
            with open(path, 'r') as f:
                content = f.read()
            console.print(Panel(
                content,
                title=f"Configuration: {path}",
                border_style="green"
            ))
        except FileNotFoundError:
            console.print(f"[red]Config file not found: {path}[/red]")
    else:
        console.print(f"[yellow]Config file: {path}[/yellow]")


@app.command()
def status():
    """Show system status."""
    
    # Create status table
    table = Table(title="System Status")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")
    
    table.add_row("OpenAI Client", "✅ Configured")
    table.add_row("VLLM Server", "🔍 Check config.yaml")
    table.add_row("Examples", "✅ Available")
    
    console.print(table)
    
    console.print("\n[yellow]Next steps:[/yellow]")
    console.print("1. Update config.yaml with your VLLM server details")
    console.print("2. Run an example: [green]python -m multi_agent_slm.cli run airline --interactive[/green]")


def main():
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
