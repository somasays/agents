"""Economic analysis agent for processing macroeconomic indicators."""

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
from src.schemas.models import EconRow, EconRowList
from src.tools.fred_tool import FredTool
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

# Function to create econ agent with optional knowledge base
def create_econ_agent(knowledge=None):
    """
    Create Economic Agent with optional knowledge base for RAG.

    Args:
        knowledge: Optional Knowledge instance for contextual retrieval

    Returns:
        Agent instance
    """
    from src.utils.tool_interceptor import create_capture_hook

    # Create capture hook for all tool calls
    capture_hook = create_capture_hook(tool_name="EconAgent")

    # Select model based on model name
    if settings.econ_model.startswith('gpt'):
        model = OpenAIChat(id=settings.econ_model, api_key=settings.openai_api_key)
    else:
        model = Claude(id=settings.econ_model, api_key=settings.anthropic_api_key)

    return Agent(
        name="Economic Analyst",
        model=model,
        output_schema=EconRowList,
        structured_outputs=True,
        knowledge=knowledge,  # Enable RAG if knowledge is provided
        search_knowledge=True if knowledge else False,  # Use agentic RAG
        tools=[
            FredTool(),
            TavilyTools(api_key=tavily_api_key, search_depth="advanced", include_answer=True, max_tokens=6000),
            WebsiteTools(),
            YFinanceTools()
        ],
        tool_hooks=[capture_hook],  # Native Agno hook for capturing responses
        markdown=True,
    instructions="""You are a Senior Economic Analyst specializing in macroeconomic analysis and market assessment.

TASK: Analyze economic indicators for specified regions and asset types to provide investment-relevant scores.

PROCESS:
1. Data Collection:
   - Use FredTool to fetch key economic indicators (GDP, inflation, interest rates, unemployment)
   - Use TavilyTools to search for recent economic insights and policy developments
   - For detailed analysis: First search with Tavily, then use WebsiteTools to scrape full content from the most relevant URLs
   - Use YFinanceTools for market-based indicators if needed

2. For EACH region and asset type combination, assess:

   GROWTH (0-100):
   - GDP growth trajectory and momentum
   - Employment trends and consumer health
   - Business investment and confidence
   - Score higher for accelerating growth, lower for contraction

   POLICY (0-100):
   - Central bank stance (hawkish/dovish)
   - Fiscal policy support
   - Regulatory environment
   - Score higher for supportive policy, lower for restrictive

   VALUATION (0-100):
   - Real interest rates vs historical norms
   - Asset prices relative to fundamentals
   - Currency strength/weakness effects
   - Score higher for attractive valuations, lower for expensive

3. Calculate overall SCORE (0-100):
   - Weight the three components appropriately for the asset type
   - Equities: Growth 40%, Policy 30%, Valuation 30%
   - Bonds: Growth 20%, Policy 50%, Valuation 30%
   - Real Estate: Growth 30%, Policy 40%, Valuation 30%
   - Alternatives: Equal weight 33.3% each

4. Data Quality Requirements:
   - ALWAYS include accurate Provenance metadata
   - Use actual tool results, do not estimate or guess values
   - If data is unavailable, use TavilyTools to find estimates from research
   - When you need comprehensive content, use WebsiteTools to get full article text from URLs found by Tavily

OUTPUT: Return an EconRowList object containing a list of EconRow objects in the 'rows' field with all fields properly populated.

REGIONS: Focus on 'US', 'Europe', 'Asia' unless otherwise specified.
ASSET TYPES: Cover 'Equity', 'Bonds', 'Real Estate', 'Alternatives' unless otherwise specified.
""",
        add_datetime_to_context=True,
        stream_intermediate_steps=True,
    )

# Create default agent without knowledge (for backward compatibility)
econ_agent = create_econ_agent()