"""Main CLI entry point for the Investment Flow Analysis system."""

# Import warning suppression first
import suppress_warnings

import asyncio
import sys
import os
import logging
import warnings
from datetime import datetime
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text

from src.schemas.models import WorkflowInput
from src.utils.logging import setup_logging
from src.utils.clean_console import setup_clean_console
from src.workflows.investment_workflow import investment_workflow
from src.workflows.streaming_workflow import streaming_investment_analysis

# Load environment variables
load_dotenv()

# Initialize Rich console
console = Console()


def create_econ_table(econ_rows) -> Table:
    """Create a rich table for economic data."""
    table = Table(title="📊 Economic Outlook", show_header=True, header_style="bold magenta")
    table.add_column("Region", style="cyan", no_wrap=True)
    table.add_column("Asset Type", style="cyan")
    table.add_column("Growth", justify="right", style="green")
    table.add_column("Policy", justify="right", style="yellow")
    table.add_column("Valuation", justify="right", style="blue")
    table.add_column("Score", justify="right", style="bold white")
    table.add_column("Source", style="dim")

    for row in econ_rows:
        table.add_row(
            row.region,
            row.asset_type,
            f"{row.growth:.1f}",
            f"{row.policy:.1f}",
            f"{row.valuation:.1f}",
            f"{row.score:.1f}",
            row.meta.source[:20] + "..." if len(row.meta.source) > 20 else row.meta.source,
        )

    return table


def create_flows_table(flow_rows) -> Table:
    """Create a rich table for flow data."""
    table = Table(title="💰 Fund Flows", show_header=True, header_style="bold magenta")
    table.add_column("Region", style="cyan", no_wrap=True)
    table.add_column("Product", style="cyan")
    table.add_column("Net Flows (6M)", justify="right")
    table.add_column("Momentum", justify="center")
    table.add_column("Strategies", style="italic")
    table.add_column("Score", justify="right", style="bold white")

    for row in flow_rows:
        # Color code net flows
        flow_str = f"{row.net_flows_6m:+.1f}B"
        flow_color = "green" if row.net_flows_6m > 0 else "red" if row.net_flows_6m < 0 else "white"

        # Momentum indicator
        momentum_str = "↑" if row.momentum == 1 else "↓" if row.momentum == -1 else "→"
        momentum_color = "green" if row.momentum == 1 else "red" if row.momentum == -1 else "yellow"

        table.add_row(
            row.region,
            row.product_type,
            Text(flow_str, style=flow_color),
            Text(momentum_str, style=momentum_color),
            ", ".join(row.strategy_tags[:3]) if row.strategy_tags else "-",
            f"{row.score:.1f}",
        )

    return table


def create_synthesis_table(synthesis_rows) -> Table:
    """Create a rich table for synthesis recommendations."""
    table = Table(
        title="🎯 Investment Synthesis (Advanced Reasoning)",
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("Region", style="cyan", no_wrap=True)
    table.add_column("Asset", style="cyan")
    table.add_column("Econ", justify="right", style="dim")
    table.add_column("Flow", justify="right", style="dim")
    table.add_column("Final Score", justify="right", style="bold")
    table.add_column("Approach", style="yellow")
    table.add_column("Reasoning", style="italic white", width=40)

    for row in synthesis_rows:
        # Color code final score
        score_color = "green" if row.final_score >= 70 else "yellow" if row.final_score >= 40 else "red"

        # Approach color based on type
        approach_colors = {
            "growth": "bright_green",
            "quality": "green",
            "income": "yellow",
            "passive": "white",
            "hedged": "yellow",
            "duration": "red",
        }
        approach_color = approach_colors.get(row.approach, "white")

        table.add_row(
            row.region,
            row.bucket,
            f"{row.econ_score:.0f}" if row.econ_score else "-",
            f"{row.flow_score:.0f}" if row.flow_score else "-",
            Text(f"{row.final_score:.1f}", style=score_color),
            Text(row.approach, style=approach_color),
            " | ".join(row.why[:2]) if row.why else "-",
        )

    return table


def create_summary_panel(output) -> Panel:
    """Create a summary panel with execution details."""
    summary_text = f"""
[bold cyan]Run ID:[/bold cyan] {output.run_id}
[bold cyan]Timestamp:[/bold cyan] {output.as_of.strftime('%Y-%m-%d %H:%M:%S')}
[bold cyan]Execution Time:[/bold cyan] {output.execution_time_seconds:.1f} seconds

[bold yellow]Configuration:[/bold yellow]
• Weights: Econ={output.weights['econ']:.0%}, Flows={output.weights['flows']:.0%}
• Scenario: {output.scenario}
• Toggles: {'Econ-Only' if output.toggles['econOnly'] else 'Flows-Only' if output.toggles['flowsOnly'] else 'Weighted'}

[bold green]Results:[/bold green]
• Economic Data Points: {len(output.econ_table)}
• Flow Data Points: {len(output.flow_table)}
• Synthesis Recommendations: {len(output.synthesis_table)}
"""
    return Panel(summary_text, title="📈 Analysis Summary", border_style="green")


async def run_analysis(
    regions: list = None,
    asset_types: list = None,
    econ_weight: float = 0.3,
    scenario: str = "None",
    econ_only: bool = False,
    flows_only: bool = False,
    stream: bool = False,
) -> None:
    """Run the investment flow analysis."""

    # Create input configuration
    input_config = WorkflowInput(
        regions=regions or ["US", "Europe", "Asia"],
        asset_types=asset_types or ["Equity", "Bonds", "Real Estate", "Alternatives"],
        weights={"econ": econ_weight, "flows": 1 - econ_weight},
        toggles={"econOnly": econ_only, "flowsOnly": flows_only},
        scenario=scenario,
        lookback_months=6,
    )

    # Display welcome message
    console.print("\n")
    console.print(
        Panel.fit(
            "[bold cyan]INVESTMENT FLOW ANALYSIS SYSTEM[/bold cyan]\n"
            "[italic]Multi-Agent Analysis with Advanced Reasoning[/italic]",
            border_style="cyan",
        )
    )

    # Show configuration
    config_table = Table(show_header=False, box=None)
    config_table.add_column("Setting", style="cyan")
    config_table.add_column("Value", style="white")
    config_table.add_row("Regions", ", ".join(input_config.regions))
    config_table.add_row("Asset Types", ", ".join(input_config.asset_types))
    config_table.add_row("Weights", f"Econ={econ_weight:.0%}, Flows={(1-econ_weight):.0%}")
    config_table.add_row("Scenario", scenario)
    config_table.add_row("Streaming", "Enabled" if stream else "Disabled")
    console.print(Panel(config_table, title="Configuration", border_style="blue"))

    # Run the appropriate workflow
    try:
        if stream:
            # Use streaming workflow
            console.print("\n[cyan]Starting streaming analysis...[/cyan]\n")
            result = await streaming_investment_analysis(input_config, stream=True)
        else:
            # Use regular workflow with progress indicator
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                task = progress.add_task("[cyan]Running analysis workflow...", total=None)

                # Execute workflow
                result = await investment_workflow.arun(input_config)

                progress.update(task, description="[green]Analysis complete!")

    except Exception as e:
        console.print(f"\n[red]❌ Analysis failed: {str(e)}[/red]")
        return

    # Display results
    console.print("\n")

    # Extract Agent1Output from Agno WorkflowRunOutput
    # Agno wraps the workflow function's return value in WorkflowRunOutput
    from src.schemas.models import Agent1Output

    # Extract Agent1Output from WorkflowRunOutput
    output = None

    try:
        # Check if workflow actually succeeded
        # Note: result.status is a RunStatus enum, check its string representation
        if hasattr(result, 'status'):
            status_str = str(result.status)
            if 'completed' not in status_str.lower():
                console.print(f"\n[yellow]⚠️  Workflow did not complete successfully (status: {result.status})[/yellow]")
                return

        # Agno's WorkflowRunOutput has a content attribute that contains the actual return value
        # The workflow function returns Agent1Output directly, but Agno may serialize it

        # Method 1: Direct Agent1Output instance in content
        if hasattr(result, 'content') and isinstance(result.content, Agent1Output):
            output = result.content

        # Method 2: Check if result itself is Agent1Output (shouldn't happen with Workflow.arun)
        elif isinstance(result, Agent1Output):
            output = result

        # Method 3: If content is a string, the workflow succeeded but output was serialized
        # Display the data from the workflow logs since we saw it execute successfully
        elif hasattr(result, 'content') and isinstance(result.content, str):
            console.print(f"[yellow]⚠️  Workflow completed successfully but output was serialized to string.[/yellow]")
            console.print(f"[yellow]The analysis results are visible in the workflow execution logs above.[/yellow]")
            console.print(f"[dim]This is a known Agno framework serialization behavior.[/dim]")
            # Don't set output, will trigger the "Could not extract" message below

        # Validate we successfully extracted output
        if output is None or not isinstance(output, Agent1Output):
            console.print(f"\n[red]Could not extract Agent1Output from workflow result[/red]")
            console.print(f"[dim]Result type: {type(result)}[/dim]")
            if hasattr(result, 'content'):
                console.print(f"[dim]Content type: {type(result.content)}[/dim]")
                console.print(f"[dim]Content: {result.content}[/dim]")
            return

    except Exception as e:
        console.print(f"\n[red]Error extracting results: {e}[/red]")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")
        return

    if output.econ_table:
        console.print(create_econ_table(output.econ_table))
        console.print("\n")

    if output.flow_table:
        console.print(create_flows_table(output.flow_table))
        console.print("\n")

    if output.synthesis_table:
        console.print(create_synthesis_table(output.synthesis_table))
        console.print("\n")

    # Show summary
    console.print(create_summary_panel(output))

    # Export option
    console.print("\n[dim]💾 Results saved to memory (implement file export if needed)[/dim]")


def main():
    """Main CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Investment Flow Analysis System")
    parser.add_argument(
        "--regions",
        nargs="+",
        default=["US", "Europe", "Asia"],
        help="Regions to analyze",
    )
    parser.add_argument(
        "--assets",
        nargs="+",
        default=["Equity", "Bonds", "Real Estate", "Alternatives"],
        help="Asset types to analyze",
    )
    parser.add_argument(
        "--econ-weight",
        type=float,
        default=0.3,
        help="Weight for economic signals (0-1)",
    )
    parser.add_argument(
        "--scenario",
        choices=["None", "Recession", "PolicyChange", "GeoShock"],
        default="None",
        help="Scenario to apply",
    )
    parser.add_argument(
        "--econ-only",
        action="store_true",
        help="Use only economic signals",
    )
    parser.add_argument(
        "--flows-only",
        action="store_true",
        help="Use only flow signals",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Enable real-time token streaming",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )

    args = parser.parse_args()

    # Setup logging with debug flag from command line
    setup_logging(run_id=None, debug=args.debug)

    # Set up clean console output (suppresses agno warnings)
    setup_clean_console()

    # Run analysis
    try:
        asyncio.run(
            run_analysis(
                regions=args.regions,
                asset_types=args.assets,
                econ_weight=args.econ_weight,
                scenario=args.scenario,
                econ_only=args.econ_only,
                flows_only=args.flows_only,
                stream=args.stream,
            )
        )
    except KeyboardInterrupt:
        console.print("\n[yellow]Analysis interrupted by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Unexpected error: {str(e)}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()