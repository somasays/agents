"""Investment workflow coordinator that orchestrates all agents."""

import time
from datetime import datetime
from typing import Optional
from uuid import uuid4

from agno.workflow import Workflow
from agno.workflow.step import Step
from agno.workflow.types import StepOutput, WorkflowExecutionInput

from src.agents.econ_agent import create_econ_agent
from src.agents.flows_agent import create_flows_agent
from src.agents.synthesis_agent import create_synthesis_agent
from src.utils.knowledge_manager import get_knowledge_manager
from src.schemas.models import Agent1Output, WorkflowInput
from src.utils.logging import get_logger, log_agent_step

logger = get_logger(__name__)


async def investment_analysis_execution(
    execution_input: WorkflowExecutionInput,
) -> StepOutput:
    """
    Execute the complete investment analysis workflow.

    This coordinates:
    1. Economic analysis via EconAgent
    2. Fund flow analysis via FlowsAgent
    3. Advanced synthesis via SynthesisAgent
    4. Optional risk assessment (future)
    """
    start_time = time.time()
    run_id = str(uuid4())

    # Get input parameters
    input_data: WorkflowInput = execution_input.input
    if isinstance(input_data, dict):
        input_data = WorkflowInput(**input_data)

    logger.info(
        "Starting investment analysis workflow",
        run_id=run_id,
        regions=input_data.regions,
        asset_types=input_data.asset_types,
        weights=input_data.weights,
        scenario=input_data.scenario,
    )

    # Initialize knowledge manager for contextual RAG
    knowledge_manager = get_knowledge_manager()
    knowledge = knowledge_manager.knowledge

    # Create agents with shared knowledge base
    # Tool interception is handled inside agent creation functions
    econ_agent = create_econ_agent(knowledge)
    flows_agent = create_flows_agent(knowledge)
    synthesis_agent = create_synthesis_agent(knowledge)

    try:
        # Phase 1: Economic Analysis
        log_agent_step("EconAgent", "Starting economic analysis", {"regions": input_data.regions})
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

        logger.info("Executing EconAgent", prompt_length=len(econ_prompt))
        econ_result = await econ_agent.arun(econ_prompt)

        # Extract rows from structured output
        if hasattr(econ_result, 'content'):
            if hasattr(econ_result.content, 'rows'):
                econ_rows = econ_result.content.rows
            elif isinstance(econ_result.content, dict) and 'rows' in econ_result.content:
                econ_rows = econ_result.content['rows']
            else:
                econ_rows = []
        else:
            econ_rows = []

        print(f"✓ Generated {len(econ_rows)} economic data rows")
        log_agent_step("EconAgent", "Completed economic analysis", {"rows_generated": len(econ_rows)})

        # Capture EconAgent output to knowledge base
        if econ_rows:
            try:
                econ_output = {
                    "agent_type": "EconAgent",
                    "rows": [row.model_dump() for row in econ_rows]
                }
                await knowledge_manager.add_tool_response_async(
                    tool_name="AgentOutput",
                    query=f"Economic analysis for {input_data.regions}",
                    response=econ_output,
                    metadata={"agent": "EconAgent", "regions": input_data.regions, "asset_types": input_data.asset_types}
                )
                print(f"  ✅ Captured {len(econ_rows)} economic rows to knowledge base")
            except Exception as e:
                print(f"  ❌ Failed to capture EconAgent output: {e}")
                logger.error(f"EconAgent output capture failed: {e}")

        # Phase 2: Fund Flow Analysis
        log_agent_step("FlowsAgent", "Starting flow analysis", {"regions": input_data.regions})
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

        logger.info("Executing FlowsAgent", prompt_length=len(flows_prompt))
        flows_result = await flows_agent.arun(flows_prompt)
        # Extract rows from structured output
        if hasattr(flows_result, 'content'):
            if hasattr(flows_result.content, 'rows'):
                flow_rows = flows_result.content.rows
            elif isinstance(flows_result.content, dict) and 'rows' in flows_result.content:
                flow_rows = flows_result.content['rows']
            else:
                flow_rows = []
        else:
            flow_rows = []

        print(f"✓ Generated {len(flow_rows)} flow data rows")
        log_agent_step("FlowsAgent", "Completed flow analysis", {"rows_generated": len(flow_rows)})

        # Capture FlowsAgent output to knowledge base
        if flow_rows:
            try:
                flows_output = {
                    "agent_type": "FlowsAgent",
                    "rows": [row.model_dump() for row in flow_rows]
                }
                await knowledge_manager.add_tool_response_async(
                    tool_name="AgentOutput",
                    query=f"Fund flow analysis for {input_data.regions}",
                    response=flows_output,
                    metadata={"agent": "FlowsAgent", "regions": input_data.regions}
                )
                print(f"  ✅ Captured {len(flow_rows)} flow rows to knowledge base")
            except Exception as e:
                print(f"  ❌ Failed to capture FlowsAgent output: {e}")
                logger.error(f"FlowsAgent output capture failed: {e}")

        # Phase 3: Advanced Synthesis
        log_agent_step("SynthesisAgent", "Starting advanced synthesis", {
            "weights": input_data.weights,
            "scenario": input_data.scenario,
        })
        print("\n🧠 PHASE 3: ADVANCED SYNTHESIS")
        print("=" * 60)

        synthesis_prompt = f"""
        You have access to a knowledge base containing:
        - EconAgent and FlowsAgent aggregated analyses
        - Raw economic data (FRED indicators, market valuations, policy updates)
        - Raw flow data (ETF prices, fund flows, Morningstar reports)

        ORIGINAL QUERY CONTEXT:
        - Regions: {input_data.regions}
        - Asset Types: {input_data.asset_types}
        - Lookback Period: {input_data.lookback_months} months

        SYNTHESIS CONFIGURATION:
        - Weights: econ={input_data.weights['econ']}, flows={input_data.weights['flows']}
        - Toggles: econOnly={input_data.toggles['econOnly']}, flowsOnly={input_data.toggles['flowsOnly']}
        - Scenario: {input_data.scenario}

        SCENARIO CONTEXT:
        {"- Apply RECESSION adjustments: Favor defensive positioning, reduce equity/property scores, increase bonds/alternatives" if input_data.scenario == "Recession" else ""}
        {"- Apply POLICYCHANGE adjustments: Consider rate sensitivity, adjust based on hawkish/dovish stance" if input_data.scenario == "PolicyChange" else ""}
        {"- Apply GEOSHOCK adjustments: Favor US safe haven assets, reduce emerging markets exposure" if input_data.scenario == "GeoShock" else ""}
        {"- BASE scenario: No adjustments, rely on fundamental data" if input_data.scenario == "None" else ""}

        YOUR TASK:
        1. Search your knowledge base comprehensively for both aggregated scores AND raw data
        2. Use specific data points (GDP values, unemployment rates, P/E ratios, flow amounts) in your analysis
        3. Synthesize investment recommendations using the specified weights and scenario adjustments
        4. Provide data-driven reasoning with explicit citations (sources, values, dates)
        5. Create synthesis rows ONLY for the requested region/asset combinations listed above
           - DO NOT create rows for asset types not in the Asset Types list
           - ONLY generate rows for: {', '.join([f"{r}/{a}" for r in input_data.regions for a in input_data.asset_types])}

        Remember: Your recommendations should be grounded in specific data points retrieved from the knowledge base.
        Quote sources and cite actual values to justify your recommendations.
        You MUST search the knowledge base for EconAgent and FlowsAgent outputs before generating recommendations.
        """

        logger.info("Executing SynthesisAgent", prompt_length=len(synthesis_prompt))
        synthesis_result = await synthesis_agent.arun(synthesis_prompt)

        # Debug synthesis_result structure
        logger.debug(f"synthesis_result type: {type(synthesis_result)}")
        logger.debug(f"synthesis_result has content: {hasattr(synthesis_result, 'content')}")
        if hasattr(synthesis_result, 'content'):
            logger.debug(f"synthesis_result.content type: {type(synthesis_result.content)}")
            logger.debug(f"synthesis_result.content has rows: {hasattr(synthesis_result.content, 'rows')}")
            if hasattr(synthesis_result.content, 'rows'):
                logger.debug(f"synthesis_result.content.rows length: {len(synthesis_result.content.rows)}")

        synthesis_rows = synthesis_result.content.rows if hasattr(synthesis_result, 'content') and hasattr(synthesis_result.content, 'rows') else []

        print(f"✓ Generated {len(synthesis_rows)} synthesis recommendations")

        # Display synthesis rows inline (in case main.py can't extract from Agno's serialization)
        if synthesis_rows:
            print("\n📊 SYNTHESIS RESULTS:")
            for i, row in enumerate(synthesis_rows, 1):
                print(f"\n  Row {i}: {row.region} / {row.bucket}")
                print(f"    Econ Score: {row.econ_score}")
                print(f"    Flow Score: {row.flow_score}")
                print(f"    Final Score: {row.final_score}")
                print(f"    Approach: {row.approach}")
                if row.why:
                    print(f"    Reasoning:")
                    for j, reason in enumerate(row.why[:2], 1):  # Show first 2 reasons
                        print(f"      {j}. {reason[:150]}..." if len(reason) > 150 else f"      {j}. {reason}")

        log_agent_step("SynthesisAgent", "Completed synthesis", {"rows_generated": len(synthesis_rows)})

        # Phase 4: Risk Assessment (placeholder for future)
        risk_rows = []
        # TODO: Implement risk agent when ready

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

        # Summary
        print("\n✅ WORKFLOW COMPLETED")
        print("=" * 60)
        print(f"Run ID: {run_id}")
        print(f"Execution Time: {execution_time:.1f} seconds")
        print(f"Economic Rows: {len(output.econ_table)}")
        print(f"Flow Rows: {len(output.flow_table)}")
        print(f"Synthesis Rows: {len(output.synthesis_table)}")

        logger.info(
            "Workflow completed successfully",
            run_id=run_id,
            execution_time=execution_time,
            econ_rows=len(output.econ_table),
            flow_rows=len(output.flow_table),
            synthesis_rows=len(output.synthesis_table),
        )

        return StepOutput(content=output)

    except Exception as e:
        error_msg = f"Workflow execution failed: {str(e)}"
        logger.error(error_msg, exc_info=True, run_id=run_id)
        print(f"\n❌ ERROR: {error_msg}")
        raise


# Create the workflow step
investment_analysis_step = Step(
    name="Investment Analysis",
    executor=investment_analysis_execution,
)

# Create the workflow
investment_workflow = Workflow(
    name="Investment Flow Analysis",
    description="Multi-agent investment analysis with economic indicators, fund flows, and advanced synthesis",
    steps=[investment_analysis_step],
    input_schema=WorkflowInput,
)