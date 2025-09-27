"""Utility script to test SynthesisAgent in isolation."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import asyncio
from src.agents.synthesis_agent import create_synthesis_agent
from src.utils.knowledge_manager import get_knowledge_manager

async def test_synthesis_agent():
    """Test SynthesisAgent with KB access."""

    print("=" * 80)
    print("SYNTHESIS AGENT TESTING")
    print("=" * 80)

    # Initialize knowledge manager
    knowledge_manager = get_knowledge_manager()
    knowledge = knowledge_manager.knowledge

    print(f"\n✓ Knowledge manager initialized")

    # Create synthesis agent with knowledge
    agent = create_synthesis_agent(knowledge)

    print(f"✓ SynthesisAgent created")
    print(f"  - Has knowledge: {agent.knowledge is not None}")
    print(f"  - Search knowledge enabled: {agent.search_knowledge}")

    # Test prompt - simple and direct
    test_prompt = """
    You have access to a knowledge base containing recent EconAgent and FlowsAgent analyses.

    TASK REQUIREMENTS:
    - Regions: ['US']
    - Asset Types: ['Equity']

    CONFIGURATION:
    - Weights: econ=0.5, flows=0.5
    - Toggles: econOnly=False, flowsOnly=False
    - Scenario: None

    Search your knowledge base for the relevant EconAgent and FlowsAgent analyses,
    then synthesize investment recommendations using the specified weights and scenario adjustments.
    Create synthesis rows for each region/asset combination.
    """

    print(f"\n" + "=" * 80)
    print("RUNNING SYNTHESIS AGENT")
    print("=" * 80)
    print(f"\n📝 Prompt:\n{test_prompt}")

    print(f"\n🚀 Agent starting...")

    try:
        result = await agent.arun(test_prompt)

        print(f"\n✓ Agent completed")

        if hasattr(result, 'content') and hasattr(result.content, 'rows'):
            rows = result.content.rows

            print(f"\n" + "=" * 80)
            print(f"RESULTS ({len(rows)} rows)")
            print("=" * 80)

            for idx, row in enumerate(rows):
                print(f"\n{'─' * 80}")
                print(f"Row #{idx + 1}")
                print(f"{'─' * 80}")
                print(f"  Region: {row.region}")
                print(f"  Bucket: {row.bucket}")
                print(f"  Econ Score: {row.econ_score} {'❌ MISSING' if row.econ_score is None else '✓'}")
                print(f"  Flow Score: {row.flow_score} {'❌ MISSING' if row.flow_score is None else '✓'}")
                print(f"  Final Score: {row.final_score}")
                print(f"  Approach: {row.approach}")
                print(f"  Why: {row.why[:2]}")
        else:
            print(f"\n❌ Unexpected result format: {result}")

    except Exception as e:
        print(f"\n❌ Error running agent: {e}")
        import traceback
        traceback.print_exc()

    # Also test knowledge search directly
    print(f"\n" + "=" * 80)
    print("TESTING DIRECT KB SEARCH")
    print("=" * 80)

    test_queries = [
        "EconAgent US Equity",
        "FlowsAgent US Equities",
        "Economic analysis US",
        "Fund flow analysis US",
        "AgentOutput",
    ]

    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        results = knowledge_manager.search(query, num_results=3)
        print(f"   Found: {len(results)} documents")

        if results:
            for i, doc in enumerate(results[:2], 1):
                # Document objects have attributes, not dict methods
                try:
                    if hasattr(doc, 'content'):
                        content = str(doc.content)[:200]
                    else:
                        content = str(doc)[:200]
                    print(f"   {i}. Preview: {content}...")
                except Exception as e:
                    print(f"   {i}. Error accessing doc: {e}")

if __name__ == "__main__":
    asyncio.run(test_synthesis_agent())