"""Streaming version of the investment workflow with real-time token display."""

import time
from datetime import datetime
from typing import Optional, AsyncIterator
from uuid import uuid4

from rich.console import Console

from src.agents.econ_agent import econ_agent
from src.agents.flows_agent import flows_agent
from src.agents.synthesis_agent import synthesis_agent
from src.schemas.models import Agent1Output, WorkflowInput, EconRow, FlowRow, SynthesisRow
from src.utils.logging import get_logger, log_agent_step
from src.utils.streaming_display import StreamingWorkflowDisplay

logger = get_logger(__name__)
console = Console()


async def streaming_investment_analysis(
    input_data: WorkflowInput,
    stream: bool = True
) -> Agent1Output:
    """
    Execute the investment analysis workflow with real-time streaming.

    Args:
        input_data: Workflow input parameters
        stream: Whether to stream tokens in real-time

    Returns:
        Complete Agent1Output with all analysis results
    """
    start_time = time.time()
    run_id = str(uuid4())

    logger.info(
        "Starting streaming investment analysis workflow",
        run_id=run_id,
        regions=input_data.regions,
        asset_types=input_data.asset_types,
        weights=input_data.weights,
        scenario=input_data.scenario,
        streaming=stream,
    )

    # Initialize streaming display
    display = StreamingWorkflowDisplay(console) if stream else None
    if display:
        display.start_workflow()

    try:
        # Phase 1: Economic Analysis
        if display:
            phase_display = display.create_phase_display(
                "🔎 PHASE 1: ECONOMIC ANALYSIS",
                "Economic Analyst"
            )
        else:
            print("\n🔎 PHASE 1: ECONOMIC ANALYSIS")
            print("=" * 60)

        econ_prompt = f"""
        Analyze economic indicators for the following:
        - Regions: {input_data.regions}
        - Asset Types: {input_data.asset_types}
        - Lookback Period: {input_data.lookback_months} months

        Provide comprehensive economic scores for each region/asset combination.
        Focus on growth trajectories, policy stances, and valuation metrics.
        """

        # Stream or run normally
        econ_rows = []
        if stream and display:
            # Collect results while streaming
            result_container = []

            async for event in econ_agent.arun(econ_prompt, stream=True):
                await phase_display.handle_event(event)

                # Check if this is a completion event with results
                if hasattr(event, 'event') and event.event == "RunCompleted":
                    if hasattr(event, 'result') and hasattr(event.result, 'content'):
                        if hasattr(event.result.content, 'rows'):
                            result_container = event.result.content.rows
                        else:
                            # Handle case where content is the actual list or object
                            content = event.result.content
                            if isinstance(content, list):
                                result_container = content
                            elif hasattr(content, '__iter__') and not isinstance(content, str):
                                result_container = list(content)
                            else:
                                result_container = []

            econ_rows = result_container
        else:
            # Non-streaming execution
            result = await econ_agent.arun(econ_prompt)
            econ_rows = result.content.rows if hasattr(result, 'content') and hasattr(result.content, 'rows') else []
            print(f"✓ Generated {len(econ_rows)} economic data rows")

        log_agent_step("EconAgent", "Completed economic analysis", {"rows_generated": len(econ_rows)})

        # Phase 2: Fund Flow Analysis
        if display:
            phase_display = display.create_phase_display(
                "📈 PHASE 2: FUND FLOW ANALYSIS",
                "Flow Analyst"
            )
        else:
            print("\n📈 PHASE 2: FUND FLOW ANALYSIS")
            print("=" * 60)

        flows_prompt = f"""
        Analyze fund flows and investment momentum for:
        - Regions: {input_data.regions}
        - Product Types: {['Equities', 'Bonds', 'Property', 'Alternatives']}
        - Lookback Period: {input_data.lookback_months} months

        Calculate net flows, momentum indicators, and identify strategy preferences.
        Provide flow scores for each region/product combination.
        """

        # Stream or run normally
        flow_rows = []
        if stream and display:
            result_container = []

            async for event in flows_agent.arun(flows_prompt, stream=True):
                await phase_display.handle_event(event)

                if hasattr(event, 'event') and event.event == "RunCompleted":
                    if hasattr(event, 'result') and hasattr(event.result, 'content'):
                        if hasattr(event.result.content, 'rows'):
                            result_container = event.result.content.rows
                        else:
                            # Handle case where content is the actual list or object
                            content = event.result.content
                            if isinstance(content, list):
                                result_container = content
                            elif hasattr(content, '__iter__') and not isinstance(content, str):
                                result_container = list(content)
                            else:
                                result_container = []

            flow_rows = result_container
        else:
            result = await flows_agent.arun(flows_prompt)
            flow_rows = result.content.rows if hasattr(result, 'content') and hasattr(result.content, 'rows') else []
            print(f"✓ Generated {len(flow_rows)} flow data rows")

        log_agent_step("FlowsAgent", "Completed flow analysis", {"rows_generated": len(flow_rows)})

        # Phase 3: Advanced Synthesis
        if display:
            phase_display = display.create_phase_display(
                "🧠 PHASE 3: ADVANCED SYNTHESIS",
                "Investment Strategist"
            )
        else:
            print("\n🧠 PHASE 3: ADVANCED SYNTHESIS")
            print("=" * 60)

        # Format data for synthesis
        econ_data_str = "\n".join([
            f"- {row.region}/{row.asset_type}: Growth={row.growth:.1f}, Policy={row.policy:.1f}, "
            f"Valuation={row.valuation:.1f}, Score={row.score:.1f}"
            for row in econ_rows
        ]) if econ_rows else "No economic data available"

        flow_data_str = "\n".join([
            f"- {row.region}/{row.product_type}: NetFlows={row.net_flows_6m:.1f}B, "
            f"Momentum={row.momentum}, Tags={row.strategy_tags}, Score={row.score:.1f}"
            for row in flow_rows
        ]) if flow_rows else "No flow data available"

        synthesis_prompt = f"""
        ECONOMIC DATA:
        {econ_data_str}

        FLOW DATA:
        {flow_data_str}

        CONFIGURATION:
        - Weights: econ={input_data.weights['econ']}, flows={input_data.weights['flows']}
        - Toggles: econOnly={input_data.toggles['econOnly']}, flowsOnly={input_data.toggles['flowsOnly']}
        - Scenario: {input_data.scenario}

        Synthesize this data using the specified weights and scenario adjustments.
        Apply advanced reasoning to:
        1. Calculate weighted scores with scenario overlays
        2. Detect divergences between economic and flow signals
        3. Identify regime changes and inflection points
        4. Provide actionable investment approaches
        5. Generate clear reasoning for each recommendation

        Create synthesis rows for each region/asset combination.
        """

        # Stream or run normally
        synthesis_rows = []
        if stream and display:
            result_container = []

            async for event in synthesis_agent.arun(synthesis_prompt, stream=True):
                await phase_display.handle_event(event)

                if hasattr(event, 'event') and event.event == "RunCompleted":
                    if hasattr(event, 'result') and hasattr(event.result, 'content'):
                        if hasattr(event.result.content, 'rows'):
                            result_container = event.result.content.rows
                        else:
                            # Handle case where content is the actual list or object
                            content = event.result.content
                            if isinstance(content, list):
                                result_container = content
                            elif hasattr(content, '__iter__') and not isinstance(content, str):
                                result_container = list(content)
                            else:
                                result_container = []

            synthesis_rows = result_container
        else:
            result = await synthesis_agent.arun(synthesis_prompt)
            synthesis_rows = result.content.rows if hasattr(result, 'content') and hasattr(result.content, 'rows') else []
            print(f"✓ Generated {len(synthesis_rows)} synthesis recommendations")

        log_agent_step("SynthesisAgent", "Completed synthesis", {"rows_generated": len(synthesis_rows)})

        # Phase 4: Risk Assessment (placeholder)
        risk_rows = []

        # Calculate execution time
        execution_time = time.time() - start_time

        # Create final output
        output = Agent1Output(
            econ_table=econ_rows if econ_rows else [],
            flow_table=flow_rows if flow_rows else [],
            synthesis_table=synthesis_rows if synthesis_rows else [],
            risk_matrix=risk_rows,
            weights=input_data.weights,
            toggles=input_data.toggles,
            scenario=input_data.scenario,
            run_id=run_id,
            as_of=datetime.now(),
            execution_time_seconds=execution_time,
        )

        # Display workflow summary
        if display:
            display.end_workflow()
        else:
            print("\n✅ WORKFLOW COMPLETED")
            print("=" * 60)
            print(f"Run ID: {run_id}")
            print(f"Execution Time: {execution_time:.1f} seconds")

        logger.info(
            "Streaming workflow completed successfully",
            run_id=run_id,
            execution_time=execution_time,
            econ_rows=len(output.econ_table),
            flow_rows=len(output.flow_table),
            synthesis_rows=len(output.synthesis_table),
            streaming=stream,
        )

        return output

    except Exception as e:
        error_msg = f"Streaming workflow execution failed: {str(e)}"
        logger.error(error_msg, exc_info=True, run_id=run_id)
        if display:
            console.print(f"[red]❌ ERROR: {error_msg}[/red]")
        else:
            print(f"\n❌ ERROR: {error_msg}")
        raise