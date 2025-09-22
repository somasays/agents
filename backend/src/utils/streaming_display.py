"""Real-time streaming display for agent outputs."""

import asyncio
from typing import Optional, Dict, Any
from datetime import datetime

from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.syntax import Syntax
from rich.text import Text
from rich.table import Table
from rich.layout import Layout

from src.utils.logging import get_logger

logger = get_logger(__name__)


class StreamingDisplay:
    """Handles real-time display of streaming agent outputs."""

    def __init__(self, console: Console):
        """Initialize streaming display handler."""
        self.console = console
        self.current_phase = ""
        self.current_agent = ""
        self.buffer = []
        self.tool_calls = []
        self.live = None
        self.layout = None
        self.progress = None
        self.current_task = None

    def start_phase(self, phase: str, agent_name: str) -> None:
        """Start a new execution phase."""
        self.current_phase = phase
        self.current_agent = agent_name
        self.buffer = []
        self.tool_calls = []

        # Print phase header
        self.console.print(f"\n{phase}")
        self.console.print("=" * 60)

    async def stream_token(self, token: Any) -> None:
        """Stream a single token to the display."""
        # Handle Pydantic models and other objects
        if hasattr(token, 'model_dump'):  # Pydantic model
            token_str = str(token.model_dump())
        elif hasattr(token, '__dict__') and not isinstance(token, str):
            # Object with attributes
            token_str = str(token)
        elif not isinstance(token, str):
            token_str = str(token)
        else:
            token_str = token

        # Add to buffer
        self.buffer.append(token_str)

        # Print directly to console for immediate feedback
        print(token_str, end="", flush=True)

    def _extract_tool_info(self, event: Any) -> tuple[str, str, dict]:
        """Extract tool information from event object.

        Args:
            event: The streaming event object

        Returns:
            Tuple of (tool_name, tool_id, tool_args)
        """
        tool_name = 'Unknown tool'
        tool_id = ''
        tool_args = {}

        # Extract from ToolExecution object if available
        if hasattr(event, 'tool') and event.tool:
            tool_name = getattr(event.tool, 'tool_name', tool_name)
            tool_id = getattr(event.tool, 'tool_call_id', tool_id)
            tool_args = getattr(event.tool, 'tool_args', tool_args)

        # Fallback to direct attributes
        if tool_name == 'Unknown tool':
            tool_name = getattr(event, 'tool_name', 'Unknown tool')
        if not tool_id:
            tool_id = getattr(event, 'tool_call_id', '')

        return tool_name, tool_id, tool_args

    def _format_tool_args(self, tool_args: dict, max_length: int = 50) -> str:
        """Format tool arguments for display.

        Args:
            tool_args: Dictionary of tool arguments
            max_length: Maximum length for string values

        Returns:
            Formatted string for display
        """
        if not tool_args:
            return ""

        args_parts = []
        for key, value in tool_args.items():
            # Truncate long string values
            if isinstance(value, str) and len(value) > max_length:
                value = f"{value[:max_length-3]}..."
            args_parts.append(f"{key}={value}")

        return f" [dim cyan]({', '.join(args_parts)})[/dim cyan]"

    def _format_tool_result(self, result: Any, max_length: int = 500) -> str:
        """Format tool result for display.

        Args:
            result: The tool result data
            max_length: Maximum length for display

        Returns:
            Formatted string for display
        """
        if result is None:
            return ""

        # Convert to string representation
        result_str = str(result)

        # Try to extract key information if it's a dict
        if isinstance(result, dict):
            # Show key-value pairs for small dicts
            if len(result) <= 5:
                parts = []
                for k, v in result.items():
                    v_str = str(v)
                    if len(v_str) > 100:
                        v_str = f"{v_str[:97]}..."
                    parts.append(f"{k}: {v_str}")
                result_str = " | ".join(parts)
            else:
                # For larger dicts, show keys and sample values
                keys = list(result.keys())[:5]
                result_str = f"Keys: {', '.join(keys)}"
                if len(result) > 5:
                    result_str += f" (+{len(result)-5} more)"

        # Truncate if too long
        if len(result_str) > max_length:
            result_str = f"{result_str[:max_length-3]}..."

        return result_str

    async def handle_event(self, event: Any) -> None:
        """Handle a streaming event from the agent."""
        event_type = getattr(event, 'event', None) or getattr(event, 'type', None)

        if event_type in ["RunContent", "run_content", "content"]:
            # Stream content token
            content = getattr(event, 'content', '') or getattr(event, 'delta', '')
            if content:
                # Handle Pydantic models and ensure content is string
                if hasattr(content, 'model_dump'):  # Pydantic model
                    content = str(content.model_dump())
                elif hasattr(content, '__dict__') and not isinstance(content, str):
                    # Object with attributes (but not string)
                    content = str(content)
                elif not isinstance(content, str):
                    content = str(content)
                await self.stream_token(content)

        elif event_type in ["ToolCallStarted", "tool_call_started"]:
            # Tool call started
            tool_name, tool_id, tool_args = self._extract_tool_info(event)
            args_str = self._format_tool_args(tool_args)

            self.console.print(f"\n🔧 [bold yellow]Tool Call:[/bold yellow] {tool_name}")
            if tool_args:
                self.console.print(f"    [dim cyan]Arguments:{args_str}[/dim cyan]")
            self.console.print("    [dim]Executing...[/dim]", end="")

            self.tool_calls.append({
                'id': tool_id,
                'name': tool_name,
                'args': tool_args,
                'start_time': datetime.now(),
                'status': 'running'
            })

        elif event_type in ["ToolCallCompleted", "tool_call_completed", "tool_call_ended"]:
            # Tool call completed
            tool_name, tool_id, _ = self._extract_tool_info(event)

            # Extract tool result from event
            tool_result = None
            if hasattr(event, 'tool') and event.tool:
                # Try to get result from tool object
                if hasattr(event.tool, 'result'):
                    tool_result = event.tool.result
                elif hasattr(event.tool, 'tool_output'):
                    tool_result = event.tool.tool_output
                elif hasattr(event.tool, 'response'):
                    tool_result = event.tool.response

            # Fallback to direct attributes
            if tool_result is None:
                tool_result = getattr(event, 'result', None) or getattr(event, 'output', None) or getattr(event, 'response', None)

            # Find and update the tool call
            for tc in self.tool_calls:
                if tc['id'] == tool_id:
                    tc['status'] = 'completed'
                    tc['end_time'] = datetime.now()
                    duration = (tc['end_time'] - tc['start_time']).total_seconds()
                    self.console.print(f" [green]✓[/green] [dim]({duration:.1f}s)[/dim]")

                    # Display tool result if available
                    if tool_result:
                        formatted_result = self._format_tool_result(tool_result)
                        if formatted_result:
                            self.console.print(f"    [dim yellow]→ Response:[/dim yellow] [dim white]{formatted_result}[/dim white]")
                    break

        elif event_type in ["ToolCallError", "tool_call_error"]:
            # Tool call error
            _, tool_id, _ = self._extract_tool_info(event)

            # Extract error message
            error = 'Unknown error'
            if hasattr(event, 'tool') and event.tool:
                error = getattr(event.tool, 'tool_call_error', error) or error
            if error == 'Unknown error':
                error = getattr(event, 'error', 'Unknown error')

            for tc in self.tool_calls:
                if tc['id'] == tool_id:
                    tc['status'] = 'error'
                    self.console.print(f" [red]✗ {error}[/red]")
                    break

        elif event_type in ["RunStarted", "run_started"]:
            # Run started
            self.console.print("[dim cyan]🚀 Agent starting...[/dim cyan]")

        elif event_type in ["ReasoningStarted", "reasoning_started"]:
            # Reasoning started
            self.console.print("\n[dim yellow]💭 Agent thinking...[/dim yellow]")

        elif event_type in ["ReasoningStep", "reasoning_step"]:
            # Reasoning step - show intermediate thoughts
            reasoning_content = getattr(event, 'reasoning_content', None) or getattr(event, 'content', None)
            if reasoning_content:
                # Truncate long reasoning for display
                display_content = str(reasoning_content)[:200]
                if len(str(reasoning_content)) > 200:
                    display_content += "..."
                self.console.print(f"[dim]   → {display_content}[/dim]")

        elif event_type in ["ReasoningCompleted", "reasoning_completed"]:
            # Reasoning completed
            self.console.print("[dim green]✓ Reasoning complete[/dim green]\n")

        elif event_type in ["RunCompleted", "run_completed"]:
            # Phase completed
            self.console.print("")  # New line after streaming
            result = getattr(event, 'result', None)
            if result:
                rows_count = len(result) if isinstance(result, list) else 1
                self.console.print(f"[green]✓ Completed: Generated {rows_count} rows[/green]")

    def create_live_display(self) -> Layout:
        """Create a live display layout for streaming."""
        layout = Layout()

        # Create sections
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3)
        )

        # Header
        header = Text(f"🤖 {self.current_agent}", style="bold cyan")
        layout["header"].update(Panel(header, title=self.current_phase))

        # Body - streaming content
        content = Text("".join(self.buffer[-1000:]))  # Keep last 1000 chars
        layout["body"].update(Panel(content, title="Output"))

        # Footer - tool calls
        if self.tool_calls:
            tool_table = Table(show_header=False, box=None)
            tool_table.add_column("Tool", style="yellow")
            tool_table.add_column("Status", style="white")

            for tc in self.tool_calls[-5:]:  # Show last 5 tool calls
                status_icon = "⏳" if tc['status'] == 'running' else "✓" if tc['status'] == 'completed' else "✗"
                tool_table.add_row(tc['name'], status_icon)

            layout["footer"].update(Panel(tool_table, title="Tool Calls"))
        else:
            layout["footer"].update(Panel("No tool calls yet", title="Tool Calls"))

        return layout

    async def stream_with_live_display(self, agent_callable, *args, **kwargs):
        """Stream agent output with live display."""
        with Live(self.create_live_display(), console=self.console, refresh_per_second=4) as live:
            self.live = live

            # Stream the agent output
            async for event in agent_callable(*args, **kwargs):
                await self.handle_event(event)

                # Update live display
                if self.live:
                    self.live.update(self.create_live_display())

                # Small delay to make streaming visible
                await asyncio.sleep(0.01)

            self.live = None

    def display_summary(self) -> None:
        """Display a summary of the streaming session."""
        summary = Panel.fit(
            f"[cyan]Phase:[/cyan] {self.current_phase}\n"
            f"[cyan]Agent:[/cyan] {self.current_agent}\n"
            f"[cyan]Tokens:[/cyan] {len(''.join(self.buffer))} characters\n"
            f"[cyan]Tool Calls:[/cyan] {len(self.tool_calls)}",
            title="Streaming Summary"
        )
        self.console.print(summary)


class StreamingWorkflowDisplay:
    """Manages streaming display for the entire workflow."""

    def __init__(self, console: Console):
        """Initialize workflow display."""
        self.console = console
        self.phase_displays = {}
        self.start_time = None

    def start_workflow(self) -> None:
        """Start workflow display."""
        self.start_time = datetime.now()
        self.console.print(
            Panel.fit(
                "[bold cyan]INVESTMENT FLOW ANALYSIS[/bold cyan]\n"
                "[dim]Real-time Streaming Enabled[/dim]",
                border_style="cyan"
            )
        )

    def create_phase_display(self, phase_name: str, agent_name: str) -> StreamingDisplay:
        """Create a display handler for a specific phase."""
        display = StreamingDisplay(self.console)
        display.start_phase(phase_name, agent_name)
        self.phase_displays[phase_name] = display
        return display

    def end_workflow(self) -> None:
        """End workflow display with summary."""
        if self.start_time:
            duration = (datetime.now() - self.start_time).total_seconds()

            # Summary statistics - safely handle mixed types in buffer
            total_tokens = 0
            for d in self.phase_displays.values():
                try:
                    # Ensure all buffer items are strings before joining
                    buffer_str = "".join(str(item) for item in d.buffer)
                    total_tokens += len(buffer_str)
                except Exception as e:
                    logger.warning(f"Error calculating tokens: {e}")
                    continue
            total_tool_calls = sum(
                len(d.tool_calls)
                for d in self.phase_displays.values()
            )

            summary = Panel(
                f"[green]✅ Workflow Complete[/green]\n\n"
                f"[cyan]Duration:[/cyan] {duration:.1f} seconds\n"
                f"[cyan]Total Tokens:[/cyan] {total_tokens:,} characters\n"
                f"[cyan]Tool Calls:[/cyan] {total_tool_calls}\n"
                f"[cyan]Phases:[/cyan] {len(self.phase_displays)}",
                title="Workflow Summary",
                border_style="green"
            )
            self.console.print(summary)