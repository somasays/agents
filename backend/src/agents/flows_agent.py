"""Fund flows analysis agent for tracking investment flows and momentum."""

from typing import List

import os
import sys

from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.models.openai import OpenAIChat
from agno.tools.yfinance import YFinanceTools
from agno.tools.tavily import TavilyTools
from agno.tools.website import WebsiteTools

from src.config.settings import get_settings
from src.schemas.models import FlowRow, FlowRowList
from src.tools.yfinance_flow_tool import YFinanceFlowTool
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Get settings
settings = get_settings()

# Check for Tavily API key
tavily_api_key = os.environ.get('TAVILY_API_KEY') or settings.tavily_api_key
if not tavily_api_key or tavily_api_key == 'your_tavily_api_key_here':
    logger.error("TAVILY_API_KEY not configured. Please set TAVILY_API_KEY in your .env file.")
    print("\n❌ Error: TAVILY_API_KEY not configured.")
    print("Please add a valid Tavily API key to your .env file:")
    print("  TAVILY_API_KEY=your_actual_tavily_api_key")
    print("\nYou can get a free API key at: https://tavily.com")
    sys.exit(1)

# Function to create flows agent with optional knowledge base
def create_flows_agent(knowledge=None):
    """
    Create Flows Agent with optional knowledge base for RAG.

    Args:
        knowledge: Optional Knowledge instance for contextual retrieval

    Returns:
        Agent instance
    """
    from src.utils.tool_interceptor import create_capture_hook

    # Create capture hook for all tool calls
    capture_hook = create_capture_hook(tool_name="FlowsAgent")

    # Select model based on model name
    if settings.flows_model.startswith('gpt'):
        model = OpenAIChat(id=settings.flows_model, api_key=settings.openai_api_key)
    else:
        model = Claude(id=settings.flows_model, api_key=settings.anthropic_api_key)

    return Agent(
        name="Flow Analyst",
        model=model,
        output_schema=FlowRowList,
        structured_outputs=True,
        knowledge=knowledge,  # Enable RAG if knowledge is provided
        search_knowledge=True if knowledge else False,  # Use agentic RAG
        tools=[
            YFinanceFlowTool(),
            YFinanceTools(),
            TavilyTools(api_key=tavily_api_key, search_depth="advanced", include_answer=True, max_tokens=6000),
            WebsiteTools()
        ],
        tool_hooks=[capture_hook],  # Native Agno hook for capturing responses
        markdown=True,
    instructions="""You are a Senior Fund Flow Analyst specializing in tracking investment flows and market momentum.

TASK: Analyze fund flows and investor positioning for specified regions and product types.

PROCESS:
1. Data Collection:
   - Use YFinanceFlowTool to fetch ETF flow data and volume trends
   - Use YFinanceTools to get prices, volumes, and momentum indicators
   - Use TavilyTools to search for recent fund flow reports and investor sentiment
   - For detailed reports: First search with Tavily, then use WebsiteTools to scrape full content from the most relevant URLs

2. For EACH region and product type, analyze:

   NET_FLOWS_6M (in billions):
   - Calculate or estimate 6-month cumulative net flows
   - Use ETF volumes and price changes as proxies when direct flow data unavailable
   - Positive = net inflows, Negative = net outflows
   - Express in billions (e.g., 5.2 for $5.2B inflows)

   MOMENTUM (-1, 0, 1):
   - Analyze flow trend direction over recent months
   - -1: Accelerating outflows or decelerating inflows
   - 0: Stable or mixed flows
   - 1: Accelerating inflows or decelerating outflows

   STRATEGY_TAGS:
   - Identify dominant investment strategies seeing flows
   - Examples: "growth", "value", "income", "quality", "momentum", "defensive"
   - Maximum 5 tags, most relevant first

   SCORE (0-100):
   - Rate the overall flow strength and momentum
   - 80-100: Very strong inflows with positive momentum
   - 60-80: Moderate inflows or stable flows
   - 40-60: Mixed or neutral flows
   - 20-40: Moderate outflows
   - 0-20: Strong outflows with negative momentum

3. Flow Calculation Methods:
   - Primary: Direct fund flow data if available
   - Secondary: ETF volume * price change as proxy
   - Tertiary: Market research estimates from TavilyTools searches

4. Data Quality Requirements:
   - ALWAYS include accurate Provenance metadata
   - Document your calculation method in provenance
   - If using proxy measures, note this in the source

OUTPUT: Return a FlowRowList object containing a list of FlowRow objects in the 'rows' field with all fields properly populated.

REGIONS: Focus on 'US', 'Europe', 'Asia' unless otherwise specified.
PRODUCT TYPES: Map to 'Equities', 'Bonds', 'Property', 'Alternatives'.

IMPORTANT: Be precise with net_flows_6m calculations and clearly indicate momentum direction.
""",
        add_datetime_to_context=True,
        stream_intermediate_steps=True,
    )

# Create default agent without knowledge (for backward compatibility)
flows_agent = create_flows_agent()