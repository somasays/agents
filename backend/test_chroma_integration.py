"""Test if Chroma integration actually works."""

import os
import sys
from datetime import datetime

# Set OpenAI API key from environment
if not os.environ.get('OPENAI_API_KEY'):
    print("ERROR: Please set OPENAI_API_KEY environment variable")
    sys.exit(1)

print("\n" + "="*60)
print("TESTING CHROMA INTEGRATION")
print("="*60)

try:
    from src.utils.knowledge_manager import KnowledgeManager
    print("✓ KnowledgeManager imported successfully")

    # Create knowledge manager
    km = KnowledgeManager(
        table_name="test_collection",
        uri="tmp/test_lancedb"
    )
    print("✓ KnowledgeManager created successfully")

    # Test adding a document
    km.add_tool_response(
        tool_name="FRED",
        query="US GDP data",
        response={
            "gdp": 2.5,
            "inflation": 3.2,
            "date": "2024-01-01"
        },
        metadata={"region": "US"}
    )
    print("✓ Document added successfully")

    # Test search
    results = km.search("GDP inflation", num_results=5)
    print(f"✓ Search executed, found {len(results)} results")

    # Test tool interceptor
    from src.utils.tool_interceptor import ToolInterceptor
    interceptor = ToolInterceptor(km)
    print("✓ ToolInterceptor created successfully")

    # Test capturing a response
    interceptor.capture_response(
        tool_name="Tavily",
        query="Federal Reserve policy",
        response={"answer": "Fed considering rate cuts"},
        metadata={"topic": "monetary_policy"}
    )
    print("✓ Tool response captured successfully")

    # Test agents with knowledge
    from src.agents.econ_agent import create_econ_agent
    agent = create_econ_agent(km.knowledge)
    print("✓ Agent created with knowledge base")

    # Verify agent configuration
    assert agent.knowledge is not None, "Agent knowledge is None!"
    assert agent.search_knowledge == True, "Agent search_knowledge is False!"
    print("✓ Agent properly configured for RAG")

    # Get stats
    stats = km.get_stats()
    print(f"✓ Knowledge base stats: {stats}")

    # Clean up
    km.clear()
    print("✓ Knowledge base cleared")

    print("\n" + "="*60)
    print("SUCCESS: All tests passed!")
    print("The context engineering system is WORKING correctly.")
    print("="*60 + "\n")

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    print("\n" + "="*60)
    print("FAILURE: System is NOT working")
    print("="*60)
    sys.exit(1)