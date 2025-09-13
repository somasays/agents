# Market Regime Analysis Agent PoC Fullstack Architecture Document

**Date:** 2025-01-26  
**Version:** 1.0 (PoC)  
**Document Type:** Architecture Document

---

## Introduction

This document outlines the complete fullstack architecture for **Market Regime Analysis Agent PoC**, including backend systems, frontend implementation, and their integration. It serves as the single source of truth for AI-driven development, ensuring consistency across the entire technology stack.

This unified approach combines what would traditionally be separate backend and frontend architecture documents, streamlining the development process for modern fullstack applications where these concerns are increasingly intertwined.

### Starter Template or Existing Project

This is **NOT** based on common starters like T3/MEAN/MERN, but rather a specialized AI agent architecture. The constraints are:
- Must use Agno framework patterns for Memory, Storage, Reasoning, Streaming
- Must demonstrate deep dive transparency for institutional compliance
- Must support real-time user intervention and progressive reasoning disclosure
- Must maintain complete audit trails for regulatory requirements

**Architecture Type:** Custom Agno + Streamlit + FastAPI + PostgreSQL
**Status:** Greenfield project with specialized requirements for AI agent transparency

### Change Log

| Date | Version | Description | Author |
|------|---------|-------------|---------|
| 2025-01-26 | 1.0 | Initial architecture document | Winston (Architect) |
| 2025-01-26 | 1.1 | Enhanced reasoning architecture with Agno COT and ReasoningTools integration | Claude Code Assistant |
| 2025-09-11 | 1.2 | Advanced Memory Architecture integration based on Agno memory cookbook patterns - Multi-layered memory system, agentic memory management, cross-session continuity, concurrent session isolation, and financial-context memory specialization | Claude Code Assistant |
| 2025-09-11 | 1.3 | **PoC Optimization:** Streamlined architecture for cookbook alignment - Simplified agent configuration, streamlined memory approach, clarified backend architecture. Advanced patterns preserved in collapsible sections for future enhancement. | Claude Code Assistant |

---

## High Level Architecture

### Technical Summary

The **Market Regime Analysis Agent PoC** implements a sophisticated Agno framework validation system using **Claude Sonnet 4.1** as the reasoning engine, **PostgreSQL with pgvector** for advanced memory management and reasoning chain storage, **Streamlit** for the professional streaming interface, and **FastAPI** for WebSocket-based real-time agent communication. 

The architecture validates all core Agno capabilities—Memory, Storage, Reasoning, and Streaming—through a single specialized agent that demonstrates institutional-grade transparency and **advanced memory patterns**. Key memory features include: multi-layered memory architecture with preference learning, agentic memory management, cross-session continuity with semantic retrieval, concurrent session isolation, and financial-context memory specialization. The system demonstrates complete reasoning chain storage, progressive reasoning disclosure, real-time user intervention capabilities, and memory-informed analysis that adapts to user patterns over time. External financial data sources (FRED, YFinance, News APIs) are integrated using proven Agno Toolkit patterns while maintaining complete audit trails for regulatory compliance.

This architecture directly validates the patterns needed for the full 10-agent platform, proving that Agno + PostgreSQL + Streaming interfaces can deliver the transparency and persistence required for institutional investment management applications.

### Platform and Infrastructure Choice

**Platform:** Local Development + Managed PostgreSQL  
**Key Services:** Streamlit server, FastAPI backend, PostgreSQL with pgvector, External APIs (FRED, YFinance, News)  
**Deployment Host and Regions:** Local development, database in US-East (closer to financial data sources)

### Repository Structure

**Structure:** Monorepo with clear separation of agent logic, tools, and interfaces  
**Monorepo Tool:** Python Poetry for dependency management (following cookbook patterns)  
**Package Organization:** Domain-driven packages (agents, tools, interfaces, config) enabling clean agent development patterns

### High Level Architecture Diagram

```mermaid
graph TB
    User[Portfolio Manager] -->|Real-time Queries| Streamlit[Streamlit Frontend]
    
    Streamlit -->|WebSocket Stream| FastAPI[FastAPI Backend]
    FastAPI -->|Agent Orchestration| AgnoAgent[Market Regime Agent]
    
    AgnoAgent -->|Memory & Storage| PostgresDB[(PostgreSQL + pgvector)]
    AgnoAgent -->|Tool Calls| ToolKit[Financial Tools Toolkit]
    AgnoAgent -->|Reasoning COT| ReasoningTools[ReasoningTools: Think/Analyze]
    
    ToolKit -->|Economic Data| FRED[FRED API]
    ToolKit -->|Market Data| YFinance[YFinance API] 
    ToolKit -->|News & Sentiment| NewsAPI[News Search API]
    
    PostgresDB -->|Reasoning Chains| AuditTrail[Audit Trail Storage]
    PostgresDB -->|Cross-Session| Memory[Memory Management]
    PostgresDB -->|User Preferences| Personalization[Preference Learning]
    PostgresDB -->|Tool Decisions| ReasoningStorage[Reasoning Chain Storage]
    
    Streamlit -->|Progressive Disclosure| ReasoningStream[Streaming Reasoning]
    Streamlit -->|Real-time Intervention| Controls[Sidebar Controls]
    
    AgnoAgent -.->|Confidence Scores| TransparencyEngine[Deep Dive Transparency]
    TransparencyEngine -.->|Data Provenance| AuditTrail
```

### Architectural Patterns

- **Agentic Architecture:** Single specialized agent with multiple integrated tools following Agno Agent patterns - _Rationale:_ Validates core agent capabilities before multi-agent complexity
- **Tool Coordination Pattern:** Integrated Toolkit classes for external API management following cookbook examples - _Rationale:_ Proven pattern for reliable external service integration and error handling
- **Advanced Memory Architecture Pattern:** Multi-layered memory system with preference learning, cross-session continuity, and agentic memory management - _Rationale:_ Demonstrates institutional-grade context persistence and user preference adaptation following Agno memory cookbook patterns
- **Persistent Memory Pattern:** PostgreSQL-based session and reasoning storage using Agno's `PostgresDb` with enhanced memory tables and vector embeddings - _Rationale:_ Enables cross-session validation, semantic memory retrieval, and institutional-grade audit trails
- **Concurrent Session Isolation Pattern:** Multi-user, multi-session memory isolation with performance optimization - _Rationale:_ Validates production-scale concurrent user support while maintaining memory boundaries and performance
- **Progressive Streaming Pattern:** WebSocket-based real-time reasoning disclosure using Agno's streaming capabilities - _Rationale:_ Critical for user intervention and transparency demonstration
- **Deep Dive Transparency Pattern:** Complete reasoning chain storage with data provenance tracking - _Rationale:_ Essential for institutional compliance and trust building
- **Enhanced Reasoning Pattern:** Native COT + ReasoningTools for structured thinking and transparent decision-making - _Rationale:_ Validates Agno's reasoning capabilities for institutional-grade transparency
- **Memory-Informed Analysis Pattern:** Analysis enhanced with user memory context, preference evolution, and cross-session learning - _Rationale:_ Provides personalized analysis that improves over time while maintaining professional standards

---

## Tech Stack

### Technology Stack Table

| Category | Technology | Version | Purpose | Rationale |
|----------|------------|---------|---------|-----------|
| Agent Framework | Agno | ^1.0.0 | Core agent framework and LLM integration | Only framework with proven Memory, Storage, Reasoning, Streaming patterns |
| Backend Language | Python | ^3.11 | Agent runtime and API development | Required by Agno framework, excellent AI/ML ecosystem |
| LLM Model | Claude Sonnet 4.1 | claude-sonnet-4-20250514 | Primary reasoning engine | Specified in PRD, best-in-class reasoning capabilities |
| Frontend Framework | Streamlit | ^1.35.0 | Interactive agent interface | Rapid development, built-in streaming, professional appearance |
| Backend Framework | FastAPI | ^0.104.0 | WebSocket streaming endpoints | High-performance async, WebSocket support, Python native |
| Database | PostgreSQL | ^14.0 | Memory and reasoning chain storage | ACID compliance for audit trails, mature ecosystem |
| Vector Database | pgvector | ^0.6.0 | Vector embeddings for memory retrieval | Integrated with PostgreSQL, proven with Agno |
| API Style | REST + WebSocket | - | HTTP endpoints + real-time streaming | REST for configuration, WebSocket for streaming |
| Cache | Redis | ^7.0 | API response caching and memory performance | Fast external API response caching, memory context caching |
| Authentication | None (PoC) | - | No auth required for PoC | PoC focuses on core agent validation |
| Memory Framework | MemoryManager | agno ^1.0.0 | Advanced memory management and preference learning | Custom memory instructions, agentic memory control, cross-session continuity |
| Memory Tools | MemoryTools | agno ^1.0.0 | Explicit memory operations for agents | Create, update, search, and manage user memories with financial context |
| Reasoning Framework | ReasoningTools | agno ^1.0.0 | Structured thinking and analysis tools | Built-in Agno tools for transparent reasoning |
| Testing Framework | pytest | ^7.4.0 | Agent and tool testing | Python standard, async support |
| Build Tool | Poetry | ^1.6.0 | Dependency management | Python best practice, reproducible builds |
| Process Manager | uvicorn | ^0.24.0 | ASGI server for FastAPI | High-performance async server |
| Economic Data | FRED API | - | Federal Reserve economic indicators | Official government source, comprehensive data |
| Market Data | YFinance | ^0.2.28 | Real-time market data | Reliable, free, comprehensive market data |
| News Data | DuckDuckGo Search | ^6.1.0 | News and sentiment analysis | Free, reliable news search without API limits |

---

## Data Models

### MarketRegimeAnalysis

**Purpose:** Core data model representing a complete market regime analysis with reasoning chain

**Key Attributes:**
- analysis_id: UUID - Unique identifier for each analysis
- session_id: UUID - Links to user session for memory persistence
- regime_classification: str - Current regime (Growth/Recession/Recovery/Expansion)
- confidence_score: float - Analysis confidence (0.0-1.0)
- economic_indicators: dict - FRED data used in analysis
- market_data: dict - YFinance market metrics
- news_context: dict - Sentiment and news analysis
- reasoning_chain: list - Step-by-step reasoning process
- tool_calls: list - Record of all external API calls
- created_at: datetime - Analysis timestamp

#### TypeScript Interface
```typescript
interface MarketRegimeAnalysis {
  analysis_id: string;
  session_id: string;
  regime_classification: 'Growth' | 'Recession' | 'Recovery' | 'Expansion' | 'Uncertain';
  confidence_score: number; // 0.0 - 1.0
  economic_indicators: {
    unemployment_rate?: number;
    inflation_rate?: number;
    fed_funds_rate?: number;
    yield_curve_slope?: number;
    [key: string]: any;
  };
  market_data: {
    vix_level?: number;
    sp500_trend?: number;
    sector_performance?: Record<string, number>;
    [key: string]: any;
  };
  news_context: {
    sentiment_score: number;
    key_topics: string[];
    source_count: number;
  };
  reasoning_chain: ReasoningStep[];
  tool_calls: ToolCall[];
  created_at: string; // ISO datetime
}

interface ReasoningStep {
  step_number: number;
  description: string;
  data_used: string[];
  conclusion: string;
  confidence_impact: number;
}

interface ToolCall {
  tool_name: string;
  arguments: Record<string, any>;
  result: any;
  execution_time: number;
  timestamp: string;
}
```

#### Relationships
- **Belongs to:** UserSession (many-to-one)
- **Contains:** Multiple ReasoningSteps (one-to-many)  
- **References:** Multiple ToolCalls (one-to-many)

### UserSession

**Purpose:** Manages user sessions and preference learning across interactions

**Key Attributes:**
- session_id: UUID - Unique session identifier
- user_preferences: dict - Learned preferences and analysis criteria
- conversation_history: list - Chat history for context
- analysis_history: list - Previous analyses for comparison
- created_at: datetime - Session start time
- last_active: datetime - Last interaction timestamp

#### TypeScript Interface
```typescript
interface UserSession {
  session_id: string;
  user_preferences: {
    preferred_indicators: string[];
    volatility_tolerance: number;
    analysis_depth: 'basic' | 'detailed' | 'comprehensive';
    notification_preferences: Record<string, boolean>;
  };
  conversation_history: Message[];
  analysis_history: string[]; // Array of analysis_ids
  created_at: string;
  last_active: string;
}
```

#### Relationships
- **Has many:** MarketRegimeAnalysis (one-to-many)
- **Contains:** ConversationHistory (embedded)

---

## API Specification

### REST API Specification

```yaml
openapi: 3.0.0
info:
  title: Market Regime Analysis Agent API
  version: 1.0.0
  description: REST and WebSocket API for the Market Regime Analysis Agent PoC
servers:
  - url: http://localhost:8000
    description: Local development server

paths:
  /api/v1/session:
    post:
      summary: Create new user session
      requestBody:
        required: false
        content:
          application/json:
            schema:
              type: object
              properties:
                user_preferences:
                  type: object
      responses:
        '201':
          description: Session created
          content:
            application/json:
              schema:
                type: object
                properties:
                  session_id:
                    type: string
                  
  /api/v1/session/{session_id}/analysis:
    get:
      summary: Get analysis history for session
      parameters:
        - name: session_id
          in: path
          required: true
          schema:
            type: string
      responses:
        '200':
          description: Analysis history
          content:
            application/json:
              schema:
                type: array
                items:
                  $ref: '#/components/schemas/MarketRegimeAnalysis'
                  
  /api/v1/analysis/{analysis_id}:
    get:
      summary: Get specific analysis with full reasoning chain
      parameters:
        - name: analysis_id
          in: path
          required: true
          schema:
            type: string
      responses:
        '200':
          description: Complete analysis details
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/MarketRegimeAnalysis'

  /ws/chat/{session_id}:
    get:
      summary: WebSocket endpoint for real-time agent interaction
      description: Handles streaming responses and real-time user intervention
      parameters:
        - name: session_id
          in: path
          required: true
          schema:
            type: string

components:
  schemas:
    MarketRegimeAnalysis:
      type: object
      properties:
        analysis_id:
          type: string
        session_id:
          type: string
        regime_classification:
          type: string
          enum: ['Growth', 'Recession', 'Recovery', 'Expansion', 'Uncertain']
        confidence_score:
          type: number
          minimum: 0.0
          maximum: 1.0
        reasoning_chain:
          type: array
          items:
            $ref: '#/components/schemas/ReasoningStep'
            
    ReasoningStep:
      type: object
      properties:
        step_number:
          type: integer
        description:
          type: string
        conclusion:
          type: string
        confidence_impact:
          type: number
```

---

## Components

### Market Regime Agent with Enhanced Reasoning

**Responsibility:** Core Agno agent that performs market regime analysis with complete reasoning transparency using native COT and ReasoningTools

**Key Interfaces:**
- `analyze_regime(query: str, criteria: dict) -> MarketRegimeAnalysis` - Main analysis entry point with reasoning capture
- `stream_analysis(query: str, criteria: dict) -> Iterator[ReasoningStep]` - Streaming analysis with progressive reasoning disclosure
- `get_reasoning_chain(analysis_id: str) -> List[ReasoningStep]` - Retrieve complete reasoning for deep dive
- `run_alternative_scenario(analysis_id: str, scenario: dict) -> MarketRegimeAnalysis` - What-if analysis with reasoning adaptation

**PoC Agent Configuration (Streamlined for Validation):**
```python
from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.tools.reasoning import ReasoningTools
from agno.db.postgres import PostgresDb

class MarketRegimeAgent:
    def __init__(self, db_url: str, anthropic_api_key: str):
        self.db = PostgresDb(db_url=db_url)
        
        self.agent = Agent(
            name="Market Regime Analyst",
            model=Claude(id="claude-sonnet-4-20250514", api_key=anthropic_api_key),
            db=self.db,
            # Streamlined memory approach for PoC
            enable_user_memories=True,
            add_history_to_context=True,
            num_history_runs=10,
            # Native reasoning (primary approach)
            reasoning=True,
            tools=[
                # Add ReasoningTools only when explicit reasoning steps needed
                ReasoningTools(think=True, analyze=True),
                FREDEconomicTools(enable_get_economic_indicators=True),
                YFinanceTools(include_tools=["get_current_stock_price", "get_company_info"]),
                DuckDuckGoTools(enable_search=True, enable_news=True)
            ],
            instructions=MARKET_REGIME_PROMPT,
            markdown=True,
        )
    
    def analyze_regime(self, query: str, criteria: dict = None):
        """Main analysis entry point with optional criteria override"""
        enhanced_query = self._enhance_query_with_criteria(query, criteria)
        return self.agent.run(enhanced_query)
    
    def _enhance_query_with_criteria(self, query: str, criteria: dict) -> str:
        """Inject user-specified criteria into query context"""
        if not criteria:
            return query
            
        criteria_context = f"""
        User Analysis Criteria:
        - Economic indicators to include: {criteria.get('economic_indicators', {})}
        - Market volatility threshold: {criteria.get('volatility_threshold', 20)}%
        - Minimum confidence threshold: {criteria.get('confidence_threshold', 0.75)}
        - Analysis time horizon: {criteria.get('time_horizon', '6 months')}
        
        Original Query: {query}
        """
        return criteria_context
```

<details>
<summary><b>🔧 Advanced Agent Configuration (Future Enhancement)</b></summary>

```python
from agno.tools.memory import MemoryTools
from agno.memory import MemoryManager

class AdvancedMarketRegimeAgent:
    def __init__(self, db_url: str, anthropic_api_key: str):
        self.db = PostgresDb(db_url=db_url)
        
        # Custom Memory Manager for Financial Analysis Context
        self.memory_manager = MemoryManager(
            model=Claude(id="claude-sonnet-4-20250514", api_key=anthropic_api_key),
            db=self.db,
            # Custom memory capture instructions for financial analysis
            additional_instructions="""
            Focus on capturing user preferences for:
            - Economic indicators they frequently reference
            - Market volatility tolerance levels
            - Analysis time horizons and depth preferences
            - Historical regime comparisons they find valuable
            - Risk assessment criteria and thresholds
            - Data sources they trust or prefer to avoid
            Store insights about their analysis patterns and decision-making preferences.
            """,
            # Enable all memory operations for maximum flexibility
            add_memories=True,
            update_memories=True,
            delete_memories=True,
            clear_memories=False,  # Preserve institutional audit trails
        )
        
        self.agent = Agent(
            name="Market Regime Analyst",
            model=Claude(id="claude-sonnet-4-20250514", api_key=anthropic_api_key),
            # Enhanced memory configuration for institutional use
            db=self.db,
            memory_manager=self.memory_manager,
            enable_user_memories=True,          # Basic memory after each run
            enable_agentic_memory=True,         # Agent can actively manage memories
            add_history_to_context=True,        # Include conversation history
            num_history_runs=10,                # Extended history for context
            # Layered reasoning approach for maximum transparency
            reasoning=True,  # Uses model's COT capabilities
            tools=[
                # Memory management tools for explicit memory operations
                MemoryTools(
                    db=self.db,
                    create_memories=True,
                    update_memories=True,
                    search_memories=True,
                ),
                # Add ReasoningTools for structured thinking
                ReasoningTools(
                    think=True,      # Step-by-step thinking
                    analyze=True,    # Analysis of results
                    add_instructions=True,  # Reasoning guidance
                    add_few_shot=True  # Include reasoning examples
                ),
                FREDEconomicTools(),
                MarketDataTools(),
                NewsSearchTools(),
                RegimeAnalysisTools()
            ],
            instructions=MARKET_REGIME_PROMPT,
            markdown=True,
            stream_intermediate_steps=True,  # Show reasoning as it happens
        )
    
    def analyze_regime_with_full_reasoning(self, query: str, criteria: dict = None):
        """Analyze with complete reasoning capture and storage"""
        enhanced_query = self._enhance_query_with_criteria(query, criteria)
        
        # Run analysis capturing reasoning_content
        response = self.agent.run(enhanced_query, stream=False)
        
        # Extract and store reasoning chain
        if hasattr(response, 'reasoning_content') and response.reasoning_content:
            self._store_reasoning_chain(
                analysis_id=response.analysis_id,
                reasoning_content=response.reasoning_content,
                response=response.content
            )
        
        return response
```

</details>

**Dependencies:** PostgresDb (memory), FinancialToolsToolkit (data), Claude model (reasoning), ReasoningTools (structured thinking)

**Technology Stack:** Agno Agent framework with reasoning patterns, Claude Sonnet 4.1, PostgreSQL for persistent memory and reasoning storage

### Financial Tools Toolkit

**Responsibility:** Integrated toolkit providing external financial data access with error handling, caching, and intelligent tool selection patterns

**Tool Architecture Patterns:**

The Financial Tools Toolkit implements multiple Agno framework patterns to provide flexible and reliable financial data access:

**1. Multi-Tool Coordination Pattern:**
```python
# Primary toolkit with selective function enabling
FREDEconomicTools(
    enable_get_economic_indicators=True,
    enable_analyze_yield_curve=True,
    enable_get_inflation_data=False,  # Disable if not needed
)

# Market data with include/exclude patterns for large toolkits
YFinanceTools(
    include_tools=["get_current_stock_price", "get_company_info", "get_historical_data"],
    exclude_tools=["get_options_chain", "get_insider_trades"]  # Reduce complexity
)

# News and sentiment analysis
DuckDuckGoTools(all=True)  # Enable all search functions
```

**2. Tool Selection Strategy Matrix:**

| Use Case | FRED Tools | YFinance Tools | News Tools | Rationale |
|----------|------------|----------------|------------|-----------|
| **Basic Regime Analysis** | `enable_economic_indicators=True` | `include_tools=["get_current_stock_price", "get_market_data"]` | `enable_search=True, enable_news=False` | Minimal overhead, focused data |
| **Comprehensive Analysis** | `all=True` | Default (all functions) | `all=True` | Complete market picture |
| **Real-time Trading** | `enable_get_economic_indicators=True` | `include_tools=["get_current_stock_price", "get_options_data"]` | `enable_news=True` | Low-latency, trading-focused |
| **Research Mode** | `all=True` | `exclude_tools=["delete_watchlist", "place_order"]` | `all=True` | Safe research operations |

**Available Tool Methods (Agent-Accessible):**

**FREDEconomicTools:**
- `get_economic_indicators(indicators: List[str]) -> Dict` - Fetch economic data series
- `analyze_yield_curve() -> Dict` - Yield curve shape and inversion analysis
- `get_inflation_data() -> Dict` - CPI and inflation metrics
- `get_employment_data() -> Dict` - Employment statistics

**YFinanceTools:**
- `get_current_stock_price(symbol: str) -> Dict` - Real-time price data
- `get_historical_data(symbol: str, period: str) -> DataFrame` - Historical prices
- `get_company_info(symbol: str) -> Dict` - Company fundamentals
- `get_analyst_recommendations(symbol: str) -> Dict` - Analyst ratings

**DuckDuckGoTools:**
- `search(query: str) -> List[Dict]` - General web search
- `search_news(query: str) -> List[Dict]` - News-specific search

**Note:** Each toolkit is independent. The agent decides which toolkit and which methods to use based on the query context.

**3. Error Handling and Fallback Patterns:**
```python
# Cascade fallback pattern for economic data
try:
    data = fred_tools.get_economic_indicators(["UNRATE", "CPIAUCSL"])
except APIError:
    # Fallback to cached data with staleness indicators
    data = cache_manager.get_with_staleness_warning(["UNRATE", "CPIAUCSL"])
    
# Parallel data gathering with timeout handling
async def gather_market_data(symbols):
    tasks = [
        asyncio.wait_for(yfinance_tools.get_data(symbol), timeout=10.0)
        for symbol in symbols
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return process_partial_results(results)
```

**4. Tool Performance Optimization:**
- **Caching Strategy:** Redis-based caching with intelligent cache invalidation
- **Rate Limiting:** Respectful API usage with exponential backoff
- **Batch Processing:** Optimize API calls through intelligent batching
- **Circuit Breaker:** Auto-disable failing APIs with gradual recovery

**Dependencies:** 
- **Primary:** FRED API, YFinance API, DuckDuckGo Search API
- **Infrastructure:** Redis (caching), asyncio (concurrent operations)
- **Monitoring:** Custom metrics for tool performance and reliability

**Technology Stack:** 
- **Framework:** Agno Toolkit patterns with multi-tool coordination
- **Reliability:** Retry logic, circuit breakers, graceful degradation  
- **Performance:** Redis caching, async operations, intelligent batching
- **Observability:** Tool execution metrics, error tracking, performance monitoring

### Streamlit Frontend Interface

**Responsibility:** Professional streaming chat interface with real-time reasoning disclosure and user intervention controls

**Core Architecture Patterns:**
Based on proven cookbook examples (agentic_rag, chess_team, gemini_tutor), the frontend implements standardized patterns:

**1. Application Structure:**
```python
# Standard Streamlit app initialization pattern
st.set_page_config(
    page_title="Market Regime Analysis PoC",
    page_icon="📈", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply common CSS for professional appearance
st.markdown(COMMON_CSS, unsafe_allow_html=True)
```

**2. Agent Initialization & Model Selection:**
```python
# Standardized agent initialization with model switching
def restart_agent(model_id: str = None, criteria: dict = None):
    target_model = model_id or st.session_state.get("current_model", MODELS[0])
    
    new_agent = get_market_regime_agent(
        model_id=target_model,
        session_id=None,  # New session for model changes
        criteria=criteria
    )
    
    st.session_state["agent"] = new_agent
    st.session_state["session_id"] = new_agent.session_id
    st.session_state["messages"] = []
    st.session_state["current_model"] = target_model

# Proven model change handler pattern
def on_model_change():
    selected_model = st.session_state.get("model_selector")
    if selected_model and selected_model in MODELS:
        current_model = st.session_state.get("current_model")
        if current_model != selected_model:
            restart_agent(model_id=selected_model)
```

**3. Real-time Intervention Controls:**
```python
# Sidebar intervention pattern from chess_team example
with st.sidebar:
    st.header("🎛️ Analysis Controls")
    
    # Dynamic criteria modification
    volatility_threshold = st.slider(
        "Volatility Threshold (VIX)", 
        min_value=10, max_value=50, value=25,
        help="Real-time adjustment affects ongoing analysis"
    )
    
    confidence_threshold = st.slider(
        "Minimum Confidence Level",
        min_value=0.5, max_value=0.95, value=0.75
    )
    
    # Real-time update trigger
    if st.button("🔄 Update Analysis Criteria", type="primary"):
        criteria = {
            'volatility_threshold': volatility_threshold,
            'confidence_threshold': confidence_threshold
        }
        st.session_state.agent.update_criteria(criteria)
        st.success("✅ Criteria updated! Analysis will adapt.")
```

**4. Streaming Response Pattern:**
```python
# Advanced streaming with progress disclosure (from deep_researcher)
def display_streaming_response(agent, question):
    with st.chat_message("assistant"):
        response_container = st.empty()
        
        with st.status("🤔 Analyzing market conditions...", expanded=True) as status:
            # Progressive reasoning disclosure
            status.write("📊 **Phase 1: Economic Data** - Fetching FRED indicators...")
            status.write("📈 **Phase 2: Market Data** - Analyzing volatility metrics...")  
            status.write("📰 **Phase 3: News Context** - Gathering sentiment data...")
            status.write("🧠 **Phase 4: Synthesis** - Generating regime classification...")
            
            # Stream response with reasoning steps
            full_response = ""
            for chunk in agent.run(question, stream=True):
                if chunk.content:
                    full_response += chunk.content
                    response_container.markdown(full_response)
                    
            status.update(label="✅ Analysis completed!", state="complete")
```

**5. Deep Dive Transparency Interface:**
```python
# Deep dive exploration pattern (from paperpal workflow)
def display_deep_dive_analysis(analysis_id: str):
    analysis = agent.get_complete_analysis(analysis_id)
    
    # Expandable reasoning chain
    with st.expander("🔍 Deep Dive: Complete Reasoning Chain", expanded=False):
        for i, step in enumerate(analysis.reasoning_steps, 1):
            st.markdown(f"**Step {i}: {step.description}**")
            st.markdown(f"*Data Used:* {', '.join(step.data_sources)}")
            st.markdown(f"*Conclusion:* {step.conclusion}")
            st.markdown(f"*Confidence Impact:* {step.confidence_impact:+.2f}")
            
            # Data provenance links
            if step.source_links:
                st.markdown("**📊 Data Sources:**")
                for source, link in step.source_links.items():
                    st.markdown(f"- [{source}]({link})")
            
            st.divider()
    
    # Alternative scenario analysis
    with st.expander("🎯 What-If Scenarios", expanded=False):
        scenario_type = st.selectbox(
            "Scenario Analysis",
            ["Higher Inflation", "Economic Recession", "Market Volatility Spike"]
        )
        
        if st.button("Run Scenario Analysis"):
            scenario_result = agent.run_alternative_scenario(
                analysis_id, scenario_type
            )
            st.markdown("**Scenario Impact:**")
            st.json(scenario_result)
```

**6. Session Management & Export:**
```python
# Session persistence pattern (from gemini_tutor)
def session_selector_widget(agent, model_id, agent_factory):
    st.sidebar.markdown("#### 💾 Session Management")
    
    # Session selection
    sessions = agent.get_user_sessions()
    if sessions:
        session_options = [f"{s.name} ({s.created_at})" for s in sessions]
        selected_session = st.sidebar.selectbox("Load Session", session_options)
        
        if st.sidebar.button("📂 Load Session"):
            session_id = sessions[session_options.index(selected_session)].id
            loaded_agent = agent_factory(model_id, session_id)
            st.session_state["agent"] = loaded_agent
            st.rerun()
    
    # Export functionality
    has_messages = len(st.session_state.get("messages", [])) > 0
    if has_messages:
        chat_export = export_chat_history("Market Regime Analysis")
        filename = f"market_regime_{agent.session_id}.md"
        
        if st.sidebar.download_button(
            "💾 Export Analysis",
            chat_export,
            file_name=filename,
            mime="text/markdown"
        ):
            st.sidebar.success("Analysis exported!")
```

**7. Error Handling & Recovery:**
```python
# Robust error handling pattern (from medical_imaging)
def handle_analysis_error(error, agent):
    if "API_RATE_LIMIT" in str(error):
        st.warning("⏳ API rate limit reached. Retrying with cached data...")
        return agent.run_with_cached_data()
    elif "NETWORK_ERROR" in str(error):
        st.error("🌐 Network error. Check your connection and try again.")
        return None
    else:
        st.error(f"❌ Analysis error: {str(error)}")
        st.info("💡 Try adjusting your analysis criteria or contact support.")
        return None
```

**Key Interfaces:**
- `chat_interface()` - Streamlit native chat with progressive streaming
- `sidebar_controls()` - Real-time criteria modification with immediate feedback
- `deep_dive_explorer(analysis_id)` - Complete reasoning chain with data provenance
- `streaming_response_handler()` - Progressive disclosure with status indicators
- `session_management()` - Cross-browser session persistence
- `export_functionality()` - Markdown export with reasoning chains

**Dependencies:** 
- Agno Agent (direct integration, no WebSocket needed)
- PostgreSQL (session persistence)
- Streamlit utilities (COMMON_CSS, display helpers)

**Technology Stack:** 
- Pure Streamlit streaming (no WebSocket complexity)
- Custom CSS for institutional-grade UI
- Progressive response rendering with st.status
- Real-time state management with st.session_state

### PoC Architecture Decision: Direct Streamlit Integration

**Responsibility:** Direct Agno integration with Streamlit for rapid PoC validation

**Architecture Decision:**
Following cookbook analysis of 15+ examples, the PoC uses **direct Streamlit-Agno integration**:

**PoC Approach (Current):**
```python
# Direct integration - proven cookbook pattern
def main():
    # Initialize agent directly in Streamlit
    if "agent" not in st.session_state:
        st.session_state["agent"] = get_market_regime_agent(
            model_id="claude-sonnet-4-20250514",
            user_id="portfolio_manager_1",
        )
    
    agent = st.session_state["agent"]
    
    # Chat interface with direct streaming
    if prompt := st.chat_input("Analyze market regime..."):
        with st.chat_message("assistant"):
            # Direct streaming from agent to UI - cookbook pattern
            for chunk in agent.run(prompt, stream=True):
                st.write(chunk.content, end="", flush=True)
```

**Advantages of Direct Integration:**
- **Proven Pattern:** Matches 15+ cookbook examples exactly
- **Reduced Complexity:** No WebSocket management or connection state
- **Faster Development:** Single process, direct agent interaction
- **Better Error Handling:** Native exception propagation
- **PoC Focus:** Validates core Agno capabilities without infrastructure overhead

<details>
<summary><b>🚀 Production Enhancement (Future)</b></summary>

**FastAPI Layer for Multi-User Scaling:**

```python
from fastapi import FastAPI, WebSocket
from agno.agent import Agent

app = FastAPI()

# Agent pool management for concurrent users
class AgentPool:
    def __init__(self):
        self.agents = {}
    
    def get_agent(self, user_id: str, session_id: str) -> Agent:
        key = f"{user_id}:{session_id}"
        if key not in self.agents:
            self.agents[key] = get_market_regime_agent(
                user_id=user_id, 
                session_id=session_id
            )
        return self.agents[key]

agent_pool = AgentPool()

@app.websocket("/ws/{user_id}/{session_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str, session_id: str):
    await websocket.accept()
    agent = agent_pool.get_agent(user_id, session_id)
    
    try:
        while True:
            # Receive query from Streamlit frontend
            data = await websocket.receive_json()
            query = data["query"]
            
            # Stream agent response
            async for chunk in agent.arun(query, stream=True):
                await websocket.send_json({
                    "type": "response_chunk",
                    "content": chunk.content,
                    "reasoning_step": chunk.reasoning_step if hasattr(chunk, 'reasoning_step') else None
                })
                
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
```

**Migration Path:**
FastAPI layer can be added later without changing agent code - just route requests through WebSocket instead of direct calls.

</details>

**Key Architecture Principles:**
- **PoC Focus:** Direct integration for rapid Agno validation  
- **Progressive Enhancement:** Complex infrastructure added only when needed
- **Session Persistence:** Leveraged through Agno's PostgreSQL integration
- **Cookbook Alignment:** Follows proven patterns exactly

**Dependencies:** 
- Agno Agent (direct instantiation following cookbook patterns)
- PostgreSQL (session and memory persistence)
- Streamlit (UI and streaming interface)

**Technology Stack:** 
- Pure Python/Streamlit application (cookbook standard)
- Direct agent method invocation 
- Built-in Streamlit session state management
- No additional server complexity for PoC

### Simplified Component Architecture

```mermaid
graph TB
    subgraph "Streamlit Application Layer"
        StreamlitUI[Streamlit Interface]
        ChatInterface[Chat Component]
        SidebarControls[Real-time Intervention]
        DeepDive[Deep Dive Explorer]
        StatusIndicators[Progress & Status]
    end
    
    subgraph "Agno Agent Layer"
        MarketAgent[Market Regime Agent]
        AgnoMemory[Advanced Memory System]
        ReasoningEngine[Reasoning + COT Tools]
        MemoryTools[Memory Management Tools]
    end
    
    subgraph "Data & Tools Layer"
        FinancialTools[Financial Toolkit]
        PostgresDB[(PostgreSQL + pgvector)]
        RedisCache[(Redis Cache)]
    end
    
    subgraph "External APIs"
        FREDAPI[FRED API]
        YFinanceAPI[YFinance API]
        NewsAPI[DuckDuckGo Search]
    end
    
    StreamlitUI --> ChatInterface
    StreamlitUI --> SidebarControls
    StreamlitUI --> DeepDive
    StreamlitUI --> StatusIndicators
    
    ChatInterface -.->|Direct Method Calls| MarketAgent
    SidebarControls -.->|Real-time Updates| MarketAgent
    DeepDive -.->|Analysis Retrieval| AgnoMemory
    StatusIndicators -.->|Progress Tracking| ReasoningEngine
    
    MarketAgent --> AgnoMemory
    MarketAgent --> ReasoningEngine
    MarketAgent --> FinancialTools
    MarketAgent --> MemoryTools
    
    AgnoMemory --> PostgresDB
    MemoryTools --> PostgresDB
    ReasoningEngine --> PostgresDB
    FinancialTools --> RedisCache
    
    FinancialTools --> FREDAPI
    FinancialTools --> YFinanceAPI
    FinancialTools --> NewsAPI
```

### PoC Project Structure (Cookbook-Aligned)

Based on cookbook patterns analysis, the project follows proven organizational patterns optimized for single-agent PoC:

```
market_regime_analysis_poc/
├── pyproject.toml              # Poetry configuration with Agno dependencies
├── README.md                   # Quick start guide following cookbook patterns
├── .env.example               # Environment template
├── .gitignore                 # Standard Python + Agno patterns
├── app.py                     # Main Streamlit application entry point
├── agents/
│   ├── __init__.py
│   ├── market_regime_agent.py # Core agent with advanced memory
│   └── tools/
│       ├── __init__.py
│       ├── fred_tools.py      # FRED API integration
│       ├── market_tools.py    # YFinance integration
│       ├── news_tools.py      # DuckDuckGo integration
│       └── analysis_tools.py  # Custom regime analysis logic
├── config/
│   ├── __init__.py
│   ├── settings.py            # Configuration management
│   └── prompts.py             # Agent prompt templates
├── utils/
│   ├── __init__.py
│   ├── database.py            # Enhanced database utilities
│   ├── streaming.py           # Streamlit streaming helpers
│   ├── memory_utils.py        # Memory management utilities
│   └── export_utils.py        # Chat export functionality
├── tests/
│   ├── __init__.py
│   ├── test_agent.py          # Agent functionality tests
│   ├── test_memory.py         # Memory system tests
│   ├── test_tools.py          # Tool integration tests
│   └── test_ui.py             # UI component tests
└── docs/
    ├── poc-market-regime-prd.md  # Product requirements
    ├── architecture.md           # This document
    └── user_guide.md            # User documentation
```

**Key PoC Architectural Principles from Cookbook Analysis:**

1. **Single Entry Point:** `app.py` following proven Streamlit app patterns
2. **Agent Centricity:** Agent as primary orchestrator (not backend API) - direct integration
3. **Tool Modularity:** Separate tool files for maintainability and testing
4. **Streamlined Memory:** Basic Agno memory patterns, enhanced later as needed
5. **Progressive Enhancement:** Start with cookbook patterns, add complexity after PoC validation
6. **Session Persistence:** Leveraging Agno's built-in PostgreSQL integration
7. **Error Resilience:** Proven error handling patterns from cookbook examples

---

## Tool Integration Patterns and Relationships

### Agno Framework Tool Integration Architecture

The Market Regime Analysis Agent implements sophisticated tool integration patterns that demonstrate core Agno framework capabilities for tool coordination, data flow management, and intelligent tool selection.

#### 1. Tool Selection and Configuration Patterns

**Small Tools Pattern (< 6 functions):** Use `enable_/disable_` flags for granular control
```python
# Small tools use enable_ flags for selective function access
agent = Agent(
    tools=[
        # Calculator with specific operations only
        CalculatorTools(
            enable_add=True,
            enable_subtract=True,
            enable_multiply=False,  # Disable complex operations
            enable_divide=False
        ),
        # Email tools for notifications only
        EmailTools(
            enable_send_email=True,
            enable_read_email=False,  # Security: no email reading
            enable_delete_email=False
        )
    ]
)
```

**Large Tools Pattern (≥ 6 functions):** Use `include_tools/exclude_tools` for efficient filtering
```python
# Large tools use include/exclude patterns
agent = Agent(
    tools=[
        # YFinance with targeted functionality
        YFinanceTools(
            include_tools=[
                "get_current_stock_price",
                "get_historical_data", 
                "get_company_info"
            ],
            # Automatically excludes all other functions
        ),
        # GitHub tools excluding dangerous operations
        GithubTools(
            exclude_tools=[
                "delete_repository",
                "force_push",
                "delete_branch"
            ]
            # Includes all other functions by default
        )
    ]
)
```

**Universal Enable Pattern:** Use `all=True` for comprehensive access
```python
# Enable all functions when full capability needed
research_agent = Agent(
    tools=[
        DuckDuckGoTools(all=True),      # All search functions
        WikipediaTools(all=True),       # All Wikipedia functions  
        ArxivTools(all=True)            # All research functions
    ]
)
```

#### 2. Agent-Driven Tool Usage in Agno

**Key Principle:** In Agno, the agent (LLM) autonomously decides which tools to call and in what order. Developers simply provide the tools; the agent handles all coordination.

**Tool Configuration for Agent Access:**
```python
# Developer provides tools - agent decides how to use them
agent = Agent(
    model=Claude(id="claude-sonnet-4.1"),
    tools=[
        FREDEconomicTools(enable_get_economic_indicators=True),
        YFinanceTools(include_tools=["get_current_stock_price", "get_historical_data"]),
        DuckDuckGoTools(enable_news=True)
    ],
    instructions=[
        "Analyze market regimes using available economic and market data",
        "Consider news sentiment when relevant to the analysis"
    ]
)

# User query
response = agent.run("What is the current market regime?")

# The agent autonomously:
# 1. Analyzes the query to understand data needs
# 2. Decides which tools are relevant
# 3. Calls tools in the optimal sequence (may be parallel or sequential)
# 4. Handles errors and retries internally
# 5. Synthesizes results into a coherent response
```

**How Agno Handles Tool Execution:**
- **Automatic Parallelization:** When the agent determines multiple tools can be called independently, Agno automatically executes them in parallel
- **Intelligent Sequencing:** If tool B needs data from tool A, the agent naturally calls them in order
- **Error Recovery:** Built-in retry logic and fallback handling within each tool
- **Result Synthesis:** The agent combines all tool outputs into unified analysis

**Example Agent Reasoning (Internal to LLM):**
```
User asks: "Analyze current market conditions"

Agent's Autonomous Decision Process:
- "I need economic indicators" → Calls FRED tool
- "Market prices would help" → Calls YFinance tool  
- "Recent news adds context" → Calls DuckDuckGo tool
- Receives all results → Synthesizes comprehensive analysis
```

The beauty of Agno is that **developers don't write orchestration logic** - they just provide well-configured tools and let the agent's intelligence handle the rest.

#### 3. Tool Error Handling and Resilience Patterns

**Cascade Fallback Pattern:**
```python
def resilient_economic_data_fetch(indicators):
    try:
        # Primary: Official FRED API
        return fred_tools.get_economic_indicators(indicators)
    except FREDAPIError as e:
        logger.warning(f"FRED API failed: {e}, trying alternative sources")
        
        try:
            # Fallback: Alternative economic data source
            return alternative_economic_tools.get_indicators(indicators)
        except AlternativeAPIError:
            
            # Last resort: Cached data with staleness warning
            cached_data = cache_manager.get_stale_data(indicators)
            if cached_data:
                return add_staleness_warning(cached_data)
            else:
                raise EconomicDataUnavailableError("All economic data sources failed")
```

**Circuit Breaker Pattern:**
```python
class ToolCircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=300):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.last_failure_time = None
        self.timeout = timeout
        self.is_open = False
    
    def call_tool(self, tool_func, *args, **kwargs):
        if self.is_open and not self._should_attempt_reset():
            raise CircuitBreakerOpenError("Tool circuit breaker is open")
        
        try:
            result = tool_func(*args, **kwargs)
            self._reset()
            return result
        except Exception as e:
            self._record_failure()
            raise e
    
    def _should_attempt_reset(self):
        return (time.time() - self.last_failure_time) > self.timeout
```

#### 4. Tool Performance Optimization Patterns

**Intelligent Caching Strategy:**
```python
class ToolCacheManager:
    def __init__(self):
        self.cache_strategies = {
            'economic_indicators': {'ttl': 3600, 'stale_while_revalidate': True},
            'stock_prices': {'ttl': 300, 'stale_while_revalidate': False},  
            'news_search': {'ttl': 1800, 'max_entries': 1000}
        }
    
    def get_with_cache(self, tool_name, function_name, *args):
        cache_key = f"{tool_name}:{function_name}:{hash(args)}"
        
        # Try cache first
        cached_result = self.redis.get(cache_key)
        if cached_result and not self._is_stale(cached_result):
            return cached_result['data']
        
        # Execute tool function
        result = self._execute_tool(tool_name, function_name, *args)
        
        # Cache result with appropriate strategy
        self._cache_result(cache_key, result, tool_name)
        return result
```

**Batch Processing Optimization:**
```python
def optimized_multi_symbol_analysis(symbols):
    # Batch symbols into optimal API call sizes
    symbol_batches = create_batches(symbols, batch_size=100)
    
    # Process batches with rate limiting
    results = []
    for batch in symbol_batches:
        batch_result = yfinance_tools.get_batch_data(batch)
        results.extend(batch_result)
        
        # Respect rate limits
        time.sleep(get_rate_limit_delay(len(batch)))
    
    return aggregate_batch_results(results)
```

#### 5. Tool Monitoring and Observability

**Tool Performance Metrics:**
```python
class ToolMetricsCollector:
    def __init__(self):
        self.metrics = {
            'tool_call_count': Counter(),
            'tool_execution_time': Histogram(),
            'tool_error_rate': Counter(),
            'tool_cache_hit_rate': Gauge()
        }
    
    def record_tool_call(self, tool_name, function_name, execution_time, success):
        self.metrics['tool_call_count'].labels(
            tool=tool_name, function=function_name
        ).inc()
        
        self.metrics['tool_execution_time'].labels(
            tool=tool_name, function=function_name
        ).observe(execution_time)
        
        if not success:
            self.metrics['tool_error_rate'].labels(
                tool=tool_name, function=function_name
            ).inc()
```

#### 6. Tool Security and Safety Patterns

**Permission-Based Tool Access:**
```python
class SecureToolManager:
    def __init__(self, user_permissions):
        self.user_permissions = user_permissions
    
    def create_agent_tools(self, user_role):
        tools = []
        
        # Basic read-only tools for all users
        tools.extend([
            FREDEconomicTools(enable_get_economic_indicators=True),
            YFinanceTools(include_tools=["get_current_stock_price", "get_company_info"])
        ])
        
        # Advanced tools for privileged users
        if user_role in ['analyst', 'portfolio_manager']:
            tools.append(YFinanceTools(all=True))
        
        # Administrative tools for admin users only
        if user_role == 'admin':
            tools.extend([
                # Admin-specific tools with full access
                DatabaseTools(all=True),
                SystemTools(exclude_tools=["delete_data", "reset_system"])
            ])
        
        return tools
```

This comprehensive tool integration architecture ensures robust, scalable, and maintainable tool coordination while demonstrating advanced Agno framework capabilities for production-ready AI agent systems.

---

## External APIs and Agent-Driven Tool Selection

### API Integration Through Agno Tools

The Market Regime Analysis Agent leverages Agno's autonomous tool selection capability, where the agent (powered by Claude Sonnet 4.1) independently decides which APIs to call based on the user's query and reasoning requirements. This demonstrates a key Agno framework principle: **the agent orchestrates all tool usage through LLM reasoning, not programmatic logic**.

### FRED API (Federal Reserve Economic Data)

- **Purpose:** Real-time economic indicators for regime analysis
- **Documentation:** https://fred.stlouisfed.org/docs/api/fred/
- **Base URL(s):** https://api.stlouisfed.org/fred/
- **Authentication:** API Key (free registration)
- **Rate Limits:** 1000 calls/day (free tier)

**Tool Integration via Agno:**
```python
# Simple tool setup - agent decides when/how to use it
agent = Agent(
    tools=[
        FREDEconomicTools(
            enable_get_economic_indicators=True,
            enable_analyze_yield_curve=True
        )
    ],
    instructions=["Analyze market regimes using economic data when relevant"]
)
# Agent autonomously calls FRED tools based on query context
```

**Key Endpoints Used (Agent-Selected):**
- `GET /fred/series/observations` - Get time series data for economic indicators
- `GET /fred/series` - Get series metadata and descriptions

**Integration Notes:** The agent automatically handles retry logic, leverages Redis caching, and gracefully falls back to cached data during outages - all through the tool implementation, not manual orchestration.

### YFinance API (Market Data)

- **Purpose:** Real-time market data and volatility metrics
- **Documentation:** https://pypi.org/project/yfinance/
- **Base URL(s):** Yahoo Finance (via yfinance Python package)  
- **Authentication:** None required
- **Rate Limits:** Soft limits, respectful usage

**Tool Integration via Agno:**
```python
# Agent intelligently selects which YFinance functions to call
agent = Agent(
    tools=[
        YFinanceTools(
            include_tools=["get_current_stock_price", "get_company_info", "get_historical_data"]
        )
    ]
)
# Agent decides when market data is needed for analysis
```

**Key Methods Available (Agent-Selected):**
- `ticker.history()` - Historical price and volume data
- `ticker.info` - Current market metrics and company information

**Integration Notes:** Built-in error handling, market hours awareness, and batch processing are handled within the tool implementation. The agent decides when and how to use these capabilities based on the analysis requirements.

### DuckDuckGo Search API (News & Sentiment)

- **Purpose:** Financial news search and sentiment analysis
- **Documentation:** https://pypi.org/project/duckduckgo-search/
- **Base URL(s):** DuckDuckGo search endpoints
- **Authentication:** None required  
- **Rate Limits:** Respectful usage, no hard limits

**Tool Integration via Agno:**
```python
# Agent autonomously searches for relevant news
agent = Agent(
    tools=[
        DuckDuckGoTools(
            enable_search=True,
            enable_news=True
        )
    ]
)
# Agent determines when news context enhances regime analysis
```

**Key Methods Available (Agent-Selected):**
- `DDGS.news()` - News search with date filtering
- `DDGS.text()` - General web search for financial content

**Integration Notes:** No API keys required, reliable news aggregation, built-in date filtering. The agent intelligently decides when news sentiment is relevant to the regime analysis.

### Agent-Driven Tool Coordination

**Key Principle:** In Agno, the agent (LLM) autonomously coordinates all tool usage based on:
1. **Query Understanding:** Agent analyzes what data is needed
2. **Tool Selection:** Agent chooses appropriate tools from available set
3. **Execution Sequencing:** Agent determines optimal order of tool calls
4. **Result Synthesis:** Agent combines tool outputs into coherent analysis

**Example Agent Reasoning Flow:**
```
User: "What is the current market regime?"

Agent's Internal Reasoning (Autonomous):
1. "I need economic indicators to assess regime"
   → Calls FREDEconomicTools.get_economic_indicators()
2. "I should check market volatility"  
   → Calls YFinanceTools.get_current_stock_price("VIX")
3. "Recent news might provide context"
   → Calls DuckDuckGoTools.search_news("federal reserve inflation")
4. Synthesizes all data into regime classification
```

This architecture demonstrates Agno's core strength: **intelligent, autonomous tool orchestration driven by LLM reasoning** rather than hard-coded workflows.

---

## Core Workflows

### Market Regime Analysis Workflow

```mermaid
sequenceDiagram
    participant User as Portfolio Manager
    participant UI as Streamlit UI
    participant API as FastAPI Backend
    participant Agent as Market Regime Agent
    participant Tools as Financial Toolkit
    participant DB as PostgreSQL
    participant External as External APIs
    
    User->>UI: "What is current market regime?"
    UI->>API: WebSocket connection + query
    API->>Agent: analyze_regime(query, criteria)
    
    Agent->>DB: Load session memory & preferences
    DB-->>Agent: Historical context + user preferences
    
    Agent->>Tools: get_economic_indicators(['UNRATE', 'CPIAUCSL'])
    Tools->>External: FRED API calls
    External-->>Tools: Economic data
    Tools-->>Agent: Processed indicators
    
    Agent->>UI: Stream: "Analyzing unemployment data..."
    
    Agent->>Tools: get_market_data(['SPY', 'VIX'])
    Tools->>External: YFinance API calls  
    External-->>Tools: Market data
    Tools-->>Agent: Market metrics
    
    Agent->>UI: Stream: "Current VIX: 18.5, analyzing volatility..."
    
    Agent->>Tools: search_financial_news("market regime economic indicators")
    Tools->>External: DuckDuckGo search
    External-->>Tools: Recent news
    Tools-->>Agent: News sentiment
    
    Agent->>UI: Stream: "News sentiment: cautiously optimistic..."
    
    Agent->>Agent: Multi-step reasoning synthesis
    Agent->>DB: Store complete reasoning chain
    
    Agent->>UI: Stream final analysis with confidence score
    UI-->>User: "Growth regime (82% confidence)"
    
    User->>UI: Click "Deep Dive: Why Growth?"
    UI->>API: GET /analysis/{analysis_id}/reasoning
    API->>DB: Retrieve reasoning chain
    DB-->>API: Complete reasoning steps
    API-->>UI: Detailed reasoning breakdown
    UI-->>User: Step-by-step analysis explanation
```

### Real-Time User Intervention Workflow

```mermaid
sequenceDiagram
    participant User as Portfolio Manager
    participant Sidebar as Sidebar Controls
    participant WS as WebSocket Handler
    participant Agent as Running Agent
    participant Analysis as Analysis Engine
    
    User->>Agent: Start analysis: "Analyze current regime"
    Agent->>Analysis: Begin multi-step reasoning
    Analysis-->>User: Stream: "Fetching economic data..."
    
    User->>Sidebar: Change volatility threshold: 20% → 30%
    Sidebar->>WS: Real-time criteria update
    WS->>Agent: Update analysis criteria mid-stream
    
    Agent->>Analysis: Adapt reasoning with new threshold
    Analysis-->>User: Stream: "Updating analysis with higher volatility threshold..."
    Analysis-->>User: Stream: "Risk assessment adjusted..."
    
    Agent-->>User: Stream: Complete analysis with updated criteria
    
    Note over User,Analysis: Analysis maintains coherence despite mid-stream changes
```

---

## Database Schema

### Core Tables Schema with Enhanced Memory Architecture

```sql
-- Enhanced user sessions with memory context
CREATE TABLE user_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,  -- Portfolio manager identifier
    session_name TEXT,
    user_preferences JSONB DEFAULT '{}',
    conversation_history JSONB DEFAULT '[]',
    memory_context JSONB DEFAULT '{}',  -- Bridge context from previous sessions
    analysis_patterns JSONB DEFAULT '{}',  -- Learned patterns and preferences
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    session_type TEXT DEFAULT 'interactive' CHECK (session_type IN ('interactive', 'batch', 'api')),
    
    -- Performance indexes
    INDEX idx_user_sessions_user_id (user_id),
    INDEX idx_user_sessions_last_active (last_active DESC)
);

-- User memory management (leverages Agno's memory tables)
CREATE TABLE user_memories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    memory TEXT NOT NULL,
    topics TEXT[] DEFAULT '{}',  -- Memory categorization
    memory_type TEXT DEFAULT 'preference' CHECK (memory_type IN ('preference', 'pattern', 'compliance', 'feedback')),
    confidence_score DECIMAL(3,2) DEFAULT 0.95 CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    memory_embedding vector(1536),  -- Vector embedding for semantic search
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Performance and search indexes
    INDEX idx_user_memories_user_id (user_id),
    INDEX idx_user_memories_type (memory_type),
    INDEX idx_user_memories_created_at (created_at DESC),
    INDEX idx_user_memories_embedding USING hnsw (memory_embedding vector_cosine_ops)
);

-- Memory evolution tracking for preference learning
CREATE TABLE memory_evolution (
    evolution_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    original_memory_id UUID REFERENCES user_memories(id),
    updated_memory_id UUID REFERENCES user_memories(id),
    change_type TEXT NOT NULL CHECK (change_type IN ('update', 'replace', 'merge', 'delete')),
    change_reason TEXT,  -- Why the memory was changed
    confidence_delta DECIMAL(4,3),  -- Change in confidence (-1.0 to 1.0)
    evidence_strength DECIMAL(3,2) DEFAULT 0.5 CHECK (evidence_strength >= 0.0 AND evidence_strength <= 1.0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_memory_evolution_user_id (user_id),
    INDEX idx_memory_evolution_created_at (created_at DESC)
);

-- Session memory bridges for cross-session continuity
CREATE TABLE session_memory_bridges (
    bridge_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    from_session_id UUID REFERENCES user_sessions(session_id),
    to_session_id UUID REFERENCES user_sessions(session_id),
    user_id TEXT NOT NULL,
    bridged_memories JSONB NOT NULL DEFAULT '[]',  -- IDs of memories bridged
    context_summary TEXT,  -- Summary of what was bridged
    bridge_strength DECIMAL(3,2) DEFAULT 0.8 CHECK (bridge_strength >= 0.0 AND bridge_strength <= 1.0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_session_bridges_user_id (user_id),
    INDEX idx_session_bridges_to_session (to_session_id)
);

-- Market regime analyses with full reasoning chains
CREATE TABLE market_regime_analyses (
    analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES user_sessions(session_id) ON DELETE CASCADE,
    regime_classification TEXT NOT NULL CHECK (regime_classification IN ('Growth', 'Recession', 'Recovery', 'Expansion', 'Uncertain')),
    confidence_score DECIMAL(3,2) NOT NULL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    economic_indicators JSONB NOT NULL DEFAULT '{}',
    market_data JSONB NOT NULL DEFAULT '{}',
    news_context JSONB NOT NULL DEFAULT '{}',
    reasoning_chain JSONB NOT NULL DEFAULT '[]',
    tool_calls JSONB NOT NULL DEFAULT '[]',
    analysis_criteria JSONB DEFAULT '{}',
    execution_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes for performance
    CONSTRAINT valid_confidence CHECK (confidence_score BETWEEN 0.0 AND 1.0)
);

-- Reasoning steps for detailed analysis breakdown
CREATE TABLE reasoning_steps (
    step_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES market_regime_analyses(analysis_id) ON DELETE CASCADE,
    step_number INTEGER NOT NULL,
    description TEXT NOT NULL,
    data_used JSONB DEFAULT '[]',
    conclusion TEXT NOT NULL,
    confidence_impact DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(analysis_id, step_number)
);

-- Tool execution records for audit trails
CREATE TABLE tool_executions (
    execution_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES market_regime_analyses(analysis_id) ON DELETE CASCADE,
    tool_name TEXT NOT NULL,
    tool_arguments JSONB NOT NULL DEFAULT '{}',
    tool_result JSONB,
    execution_time_ms INTEGER,
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    api_endpoint TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_analyses_session_id ON market_regime_analyses(session_id);
CREATE INDEX idx_analyses_created_at ON market_regime_analyses(created_at DESC);
CREATE INDEX idx_analyses_regime ON market_regime_analyses(regime_classification);
CREATE INDEX idx_reasoning_analysis_id ON reasoning_steps(analysis_id);
CREATE INDEX idx_tool_executions_analysis_id ON tool_executions(analysis_id);
CREATE INDEX idx_sessions_last_active ON user_sessions(last_active DESC);

-- Enable pgvector for future memory/embedding features
CREATE EXTENSION IF NOT EXISTS vector;

-- Example table for conversation embeddings (future enhancement)
CREATE TABLE conversation_embeddings (
    embedding_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES user_sessions(session_id) ON DELETE CASCADE,
    message_content TEXT NOT NULL,
    embedding vector(1536), -- OpenAI embedding dimensions
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX ON conversation_embeddings USING hnsw (embedding vector_cosine_ops);
```

---

## Enhanced Reasoning Architecture

### Reasoning Patterns Implementation

The Market Regime Analysis Agent implements sophisticated reasoning patterns using Agno's native capabilities and ReasoningTools to achieve institutional-grade transparency.

#### 1. Native Chain-of-Thought Reasoning (PoC Approach)

**Streamlined Configuration:**
```python
# Simple, effective reasoning for PoC validation
agent = Agent(
    model=Claude(id="claude-sonnet-4-20250514"),
    reasoning=True,  # Primary reasoning approach
    tools=[ReasoningTools(think=True, analyze=True), ...],  # Only when needed
    stream_intermediate_steps=True  # Progressive disclosure
)
```

<details>
<summary><b>🔧 Advanced Reasoning Capture (Future Enhancement)</b></summary>

**Full Reasoning Content Capture:**
```python
def analyze_regime_with_reasoning(self, query: str):
    """Capture complete reasoning chain"""
    response = self.agent.run(query, stream=False)
    
    # Extract reasoning_content for storage
    if hasattr(response, 'reasoning_content'):
        reasoning_chain = self._parse_reasoning_content(response.reasoning_content)
        self._store_reasoning_chain(reasoning_chain, response.analysis_id)
    
    return response

def _parse_reasoning_content(self, reasoning_content: str) -> List[ReasoningStep]:
    """Parse raw reasoning into structured steps"""
    # Extract thinking steps, data usage, and confidence impacts
    steps = []
    for step_text in self._extract_reasoning_steps(reasoning_content):
        step = ReasoningStep(
            description=step_text['description'],
            data_used=step_text['data_references'],
            conclusion=step_text['conclusion'],
            confidence_impact=step_text['confidence_delta']
        )
        steps.append(step)
    return steps
```

</details>

#### 2. Progressive Streaming with Reasoning Disclosure

**Streaming Implementation:**
```python
async def stream_analysis_with_reasoning(self, query: str):
    """Stream with progressive reasoning transparency"""
    reasoning_buffer = []
    
    async for event in self.agent.run(
        query, 
        stream=True,
        stream_intermediate_steps=True,
        show_full_reasoning=True
    ):
        # Stream reasoning steps as they happen
        if hasattr(event, 'content') and event.content:
            yield {
                'type': 'reasoning_step',
                'content': event.content,
                'timestamp': datetime.now().isoformat(),
                'step_type': self._classify_reasoning_step(event.content)
            }
            reasoning_buffer.append(event.content)
        
        # Capture final response with complete reasoning
        if hasattr(event, 'reasoning_content'):
            complete_reasoning = ''.join(reasoning_buffer)
            yield {
                'type': 'final_response',
                'content': event.content,
                'reasoning_content': complete_reasoning,
                'confidence_score': self._extract_confidence(event.content)
            }
```

#### 3. ReasoningTools Integration

**Structured Thinking Tools:**
```python
# ReasoningTools provide structured thinking capabilities
ReasoningTools(
    think=True,          # "Think" tool for step-by-step reasoning
    analyze=True,        # "Analyze" tool for result evaluation  
    add_instructions=True, # Add reasoning guidance to agent
    add_few_shot=True    # Include reasoning examples
)
```

**Tool Usage Pattern:**
```
User: "What is the current market regime?"

Agent's ReasoningTools Usage:
1. Think: "I need to analyze economic indicators, market data, and sentiment"
2. [Calls FRED tools for unemployment, inflation data]
3. Analyze: "Economic indicators show steady employment, moderate inflation"
4. [Calls YFinance for market volatility]  
5. Think: "VIX at 18 suggests normal volatility, consistent with growth regime"
6. [Calls DuckDuckGo for recent news]
7. Analyze: "News sentiment is cautiously optimistic, supports growth classification"
8. Think: "Synthesizing: economic fundamentals + market stability + positive sentiment = Growth regime with 78% confidence"
```

#### 4. Alternative Reasoning Model Pattern

**Separate Reasoning Engine:**
```python
# Optional: Use specialized reasoning model for complex analysis
class AdvancedMarketRegimeAgent:
    def __init__(self):
        self.agent = Agent(
            model=Claude(id="claude-sonnet-4-20250514"),
            # Separate reasoning model for deeper analysis
            reasoning_model=OpenAIResponses(id="o3-mini"),  # Or DeepSeek
            tools=[ReasoningTools(), FREDTools(), YFinanceTools()],
            reasoning=True
        )
```

#### 5. Reasoning Chain Storage and Retrieval

**Enhanced Database Schema for Reasoning:**
```sql
-- Enhanced reasoning storage with tool decision tracking
CREATE TABLE reasoning_chains (
    chain_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES market_regime_analyses(analysis_id),
    reasoning_content TEXT NOT NULL,  -- Full reasoning from agent
    reasoning_summary TEXT,           -- Condensed summary for UI
    tool_decisions JSONB,             -- Why each tool was chosen
    confidence_breakdown JSONB,       -- Mathematical confidence calculation
    alternative_scenarios JSONB,      -- What-if analyses considered
    reasoning_type TEXT DEFAULT 'native_cot', -- native_cot, reasoning_tools, hybrid
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tool decision tracking for transparency
CREATE TABLE tool_decision_logs (
    decision_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chain_id UUID REFERENCES reasoning_chains(chain_id),
    tool_name TEXT NOT NULL,
    decision_reason TEXT NOT NULL,      -- Why this tool was chosen
    alternatives_considered JSONB,      -- Other tools considered
    data_quality_assessment JSONB,     -- Assessment of tool's data quality
    execution_order INTEGER,
    reasoning_step_reference TEXT,      -- Link to specific reasoning step
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Reasoning step details
CREATE TABLE detailed_reasoning_steps (
    step_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chain_id UUID REFERENCES reasoning_chains(chain_id),
    step_number INTEGER NOT NULL,
    step_type TEXT NOT NULL, -- 'think', 'analyze', 'tool_call', 'synthesis'
    description TEXT NOT NULL,
    data_used JSONB DEFAULT '[]',
    intermediate_conclusion TEXT,
    confidence_impact DECIMAL(4,3), -- Can be negative
    tool_calls_in_step JSONB,
    reasoning_depth TEXT DEFAULT 'surface', -- surface, intermediate, deep
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(chain_id, step_number)
);
```

#### 6. Deep Dive Transparency Features

**Reasoning Chain Exploration:**
```python
def get_deep_dive_analysis(self, analysis_id: str) -> Dict:
    """Retrieve complete reasoning transparency"""
    
    # Get base analysis
    analysis = self.get_analysis(analysis_id)
    
    # Get reasoning chain
    reasoning_chain = self.get_reasoning_chain(analysis_id)
    
    # Get tool decision logs
    tool_decisions = self.get_tool_decisions(analysis_id)
    
    # Generate confidence breakdown
    confidence_math = self._generate_confidence_breakdown(reasoning_chain)
    
    return {
        'analysis': analysis,
        'reasoning_steps': reasoning_chain,
        'tool_decisions': tool_decisions,
        'confidence_breakdown': confidence_math,
        'data_provenance': self._trace_data_sources(analysis_id),
        'alternative_scenarios': self._get_alternative_scenarios(analysis_id)
    }

def run_alternative_scenario(self, analysis_id: str, scenario: Dict) -> Dict:
    """Run what-if analysis with reasoning adaptation"""
    
    # Get original analysis context
    original_analysis = self.get_analysis(analysis_id)
    
    # Modify context with scenario parameters
    modified_query = self._apply_scenario_modifications(
        original_analysis.query, 
        scenario
    )
    
    # Run analysis with scenario
    scenario_response = self.agent.run(
        f"Re-analyze with modified assumptions: {modified_query}",
        reasoning=True
    )
    
    # Store scenario analysis
    self._store_scenario_analysis(analysis_id, scenario, scenario_response)
    
    return {
        'original_regime': original_analysis.regime_classification,
        'scenario_regime': scenario_response.regime_classification,
        'confidence_change': scenario_response.confidence_score - original_analysis.confidence_score,
        'reasoning_adaptation': scenario_response.reasoning_content
    }
```

#### 7. Multi-Agent Reasoning Team (Optional)

**Team-Based Analysis Pattern:**
```python
from agno.team.team import Team

# Create specialized reasoning agents
economic_analyst = Agent(
    name="Economic Analyst",
    model=Claude(id="claude-sonnet-4-20250514"),
    reasoning=True,
    tools=[FREDEconomicTools(), ReasoningTools()],
    role="Analyze economic indicators with detailed reasoning"
)

market_analyst = Agent(
    name="Market Analyst", 
    model=Claude(id="claude-sonnet-4-20250514"),
    reasoning=True,
    tools=[YFinanceTools(), ReasoningTools()],
    role="Analyze market data and volatility with reasoning"
)

# Team for coordinated reasoning
regime_analysis_team = Team(
    name="Market Regime Team",
    members=[economic_analyst, market_analyst],
    reasoning=True,  # Enable team-level reasoning coordination
    instructions="Synthesize individual analyses with transparent reasoning",
    show_members_responses=True,  # Full transparency
    markdown=True
)
```

This enhanced reasoning architecture ensures complete transparency and auditability while demonstrating Agno's advanced reasoning capabilities for institutional investment management applications.

---

## Advanced Memory Architecture

### Memory Patterns Implementation

The Market Regime Analysis Agent implements memory patterns using Agno's capabilities for context persistence and user preference learning.

#### 1. PoC Memory Architecture (Streamlined)

**Simple, Effective Memory Management:**
```python
# Streamlined memory approach for PoC validation
class MarketRegimeAgent:
    def __init__(self, db_url: str, anthropic_api_key: str):
        self.db = PostgresDb(db_url=db_url)
        
        self.agent = Agent(
            model=Claude(id="claude-sonnet-4-20250514", api_key=anthropic_api_key),
            db=self.db,
            # Simple but effective memory configuration
            enable_user_memories=True,      # Basic memory after each run
            add_history_to_context=True,    # Include conversation history  
            num_history_runs=10,            # Reasonable history for context
        )
```

<details>
<summary><b>🧠 Advanced Multi-Layered Memory Architecture (Future Enhancement)</b></summary>

**Three-Tier Memory System:**
```python
class AdvancedMarketRegimeMemorySystem:
    def __init__(self, db: PostgresDb):
        self.db = db
        
        # Tier 1: Session Memory (immediate context)
        self.session_memory = SessionMemoryManager(
            db=self.db,
            retention_policy="session_end",
            max_history_runs=20
        )
        
        # Tier 2: User Preference Memory (cross-session learning)
        self.preference_memory = UserPreferenceManager(
            db=self.db,
            memory_manager=MemoryManager(
                model=Claude(id="claude-sonnet-4-20250514"),
                db=self.db,
                additional_instructions=FINANCIAL_MEMORY_INSTRUCTIONS,
                add_memories=True,
                update_memories=True,
                delete_memories=True
            )
        )
        
        # Tier 3: Institutional Knowledge Base (persistent insights)
        self.knowledge_base = InstitutionalMemoryManager(
            db=self.db,
            retention_policy="permanent",
            compliance_mode=True  # Preserve audit trails
        )
```

</details>

#### 2. Financial-Context Memory Specialization

**Custom Memory Instructions for Market Analysis:**
```python
FINANCIAL_MEMORY_INSTRUCTIONS = """
Capture and maintain memories focused on financial analysis preferences:

PREFERENCE CATEGORIES:
1. Economic Indicators:
   - Preferred economic data sources (FRED series preferences)
   - Historical lookback periods (3M, 6M, 12M preferences)
   - Economic indicator weights in analysis decisions

2. Market Analysis Patterns:
   - Volatility thresholds and risk tolerance levels
   - Sector focus areas and geographic preferences
   - Analysis depth requirements (basic/detailed/comprehensive)

3. Decision-Making Context:
   - Previous regime classifications and confidence levels
   - Reasoning chain preferences (tool selection patterns)
   - Alternative scenario interest areas

4. Institutional Compliance:
   - Data provenance requirements
   - Audit trail preferences
   - Regulatory reporting needs

MEMORY EVOLUTION:
- Update preferences based on user feedback patterns
- Learn from repeated query types and criteria adjustments
- Adapt analysis depth based on user engagement with reasoning chains
- Maintain compliance context across all interactions

EXCLUDE FROM MEMORY:
- Personally identifiable information beyond professional context
- Specific investment positions or portfolio details
- Confidential market intelligence or insider information
"""
```

#### 3. Cross-Session Memory Continuity

**Session Bridge Architecture:**
```python
class SessionBridgeManager:
    def __init__(self, memory_manager: MemoryManager):
        self.memory_manager = memory_manager
        
    def initialize_new_session(self, user_id: str, session_id: str) -> Dict:
        """Bridge user context from previous sessions"""
        
        # Retrieve persistent user preferences
        user_memories = self.memory_manager.get_user_memories(
            user_id=user_id,
            retrieval_method="semantic",
            query="financial analysis preferences and patterns"
        )
        
        # Retrieve recent analysis history for context
        recent_analyses = self.memory_manager.search_user_memories(
            user_id=user_id,
            limit=5,
            retrieval_method="last_n"
        )
        
        # Create session context bridge
        session_context = {
            "user_preferences": self._extract_preferences(user_memories),
            "recent_context": self._summarize_recent_analyses(recent_analyses),
            "analysis_patterns": self._identify_patterns(user_memories),
            "compliance_requirements": self._get_compliance_context(user_id)
        }
        
        return session_context
    
    def cross_session_comparison(self, user_id: str, current_analysis: Dict) -> Dict:
        """Compare current analysis with historical patterns"""
        
        # Semantic search for similar previous analyses
        similar_analyses = self.memory_manager.search_user_memories(
            user_id=user_id,
            query=f"market regime analysis {current_analysis['regime_classification']}",
            retrieval_method="semantic",
            limit=3
        )
        
        return {
            "historical_comparisons": similar_analyses,
            "confidence_evolution": self._track_confidence_patterns(user_id),
            "preference_drift": self._detect_preference_changes(user_id)
        }
```

#### 4. Agentic Memory Management Integration

**Memory Tools for Explicit Memory Control:**
```python
# Integration with agent's tool set for memory management

class EnhancedMarketRegimeAgent(MarketRegimeAgent):
    def __init__(self, db_url: str, anthropic_api_key: str):
        super().__init__(db_url, anthropic_api_key)
        
        # Add memory management capabilities to tools
        self.memory_tools = MemoryTools(
            db=self.db,
            create_memories=True,
            update_memories=True,
            search_memories=True,
            # Custom memory search prompts for financial context
            memory_search_instructions="""
            When searching memories for financial analysis context:
            1. Prioritize recent preference changes and pattern evolution
            2. Include confidence level patterns and accuracy tracking
            3. Consider seasonal or market cycle influences on preferences
            4. Maintain context of regulatory and compliance requirements
            """
        )
        
        # Enhanced agent with memory tools
        self.agent.tools.append(self.memory_tools)
    
    def analyze_with_memory_context(self, query: str, user_id: str, session_id: str):
        """Analysis with full memory context integration"""
        
        # Load user context from memory
        memory_context = self._load_user_memory_context(user_id)
        
        # Enhance query with memory-informed context
        enhanced_query = f"""
        User Context from Memory:
        {memory_context}
        
        Current Query: {query}
        
        Please provide analysis taking into account the user's established preferences,
        previous analysis patterns, and any evolution in their analytical approach.
        """
        
        # Run analysis with memory context
        response = self.agent.run(
            enhanced_query,
            user_id=user_id,
            session_id=session_id,
            stream=True
        )
        
        return response
```

#### 5. Memory Retrieval Strategies for Financial Analysis

**Multi-Modal Memory Retrieval:**
```python
class FinancialMemoryRetrieval:
    def __init__(self, memory_manager: MemoryManager):
        self.memory_manager = memory_manager
    
    def get_analysis_context(self, user_id: str, analysis_type: str) -> Dict:
        """Retrieve relevant memory context for specific analysis types"""
        
        retrieval_strategies = {
            "regime_analysis": {
                "recent_patterns": ("last_n", 3),
                "similar_contexts": ("semantic", f"market regime {analysis_type}"),
                "preference_evolution": ("agentic", "How have this user's regime analysis preferences changed?")
            },
            "risk_assessment": {
                "volatility_tolerance": ("semantic", "volatility thresholds risk tolerance"),
                "historical_accuracy": ("agentic", "What is this user's track record with risk assessments?"),
                "compliance_requirements": ("semantic", "regulatory compliance audit requirements")
            },
            "scenario_analysis": {
                "preferred_scenarios": ("semantic", "alternative scenarios what-if analysis"),
                "scenario_accuracy": ("agentic", "How accurate have this user's scenario analyses been?"),
                "stress_test_preferences": ("last_n", 5)
            }
        }
        
        strategy = retrieval_strategies.get(analysis_type, {})
        context = {}
        
        for context_type, (method, query_or_limit) in strategy.items():
            if method == "semantic":
                memories = self.memory_manager.search_user_memories(
                    user_id=user_id,
                    query=query_or_limit,
                    retrieval_method="semantic",
                    limit=5
                )
            elif method == "last_n":
                memories = self.memory_manager.search_user_memories(
                    user_id=user_id,
                    limit=query_or_limit,
                    retrieval_method="last_n"
                )
            elif method == "agentic":
                memories = self.memory_manager.search_user_memories(
                    user_id=user_id,
                    query=query_or_limit,
                    retrieval_method="agentic",
                    limit=3
                )
            
            context[context_type] = memories
        
        return context
```

#### 6. Concurrent Session Memory Isolation

**Multi-User Session Architecture:**
```python
class ConcurrentSessionManager:
    def __init__(self, db: PostgresDb):
        self.db = db
        self.active_sessions = {}
        self.session_locks = {}
    
    async def manage_concurrent_sessions(self, sessions: List[SessionRequest]) -> Dict:
        """Handle multiple concurrent user sessions with memory isolation"""
        
        # Process sessions concurrently while maintaining memory isolation
        session_tasks = []
        for session in sessions:
            # Create isolated memory context for each session
            session_memory = self._create_isolated_memory_context(
                user_id=session.user_id,
                session_id=session.session_id
            )
            
            # Create concurrent task with memory isolation
            task = asyncio.create_task(
                self._process_session_with_memory(session, session_memory)
            )
            session_tasks.append(task)
        
        # Execute all sessions concurrently
        results = await asyncio.gather(*session_tasks, return_exceptions=True)
        
        return self._consolidate_session_results(results)
    
    def _create_isolated_memory_context(self, user_id: str, session_id: str):
        """Create memory context isolated to specific user/session"""
        
        return {
            "user_memories": self._get_user_memories(user_id),
            "session_state": self._initialize_session_state(session_id),
            "memory_lock": self._acquire_memory_lock(user_id),
            "isolation_boundary": f"{user_id}:{session_id}"
        }
```

#### 7. Memory Performance Optimization

**Memory Performance Patterns:**
```python
class MemoryPerformanceOptimizer:
    def __init__(self, db: PostgresDb):
        self.db = db
        self.memory_cache = MemoryCache(ttl=3600)  # 1-hour cache
        
    def optimize_memory_retrieval(self, user_id: str, query_context: str):
        """Optimize memory retrieval for performance"""
        
        # Check cache first
        cache_key = f"memory:{user_id}:{hash(query_context)}"
        cached_memories = self.memory_cache.get(cache_key)
        
        if cached_memories and not self._is_stale(cached_memories):
            return cached_memories
        
        # Parallel memory retrieval for different contexts
        memory_tasks = [
            self._get_preference_memories(user_id),
            self._get_recent_context(user_id),
            self._get_similar_analyses(user_id, query_context)
        ]
        
        memories = asyncio.gather(*memory_tasks)
        
        # Cache results with intelligent TTL based on memory type
        self.memory_cache.set(
            cache_key,
            memories,
            ttl=self._calculate_optimal_ttl(memories)
        )
        
        return memories
    
    def _calculate_optimal_ttl(self, memories: List) -> int:
        """Calculate optimal cache TTL based on memory volatility"""
        
        # Preference memories: longer TTL (4 hours)
        # Recent context: shorter TTL (30 minutes)  
        # Analysis patterns: medium TTL (2 hours)
        
        memory_types = self._classify_memory_types(memories)
        base_ttl = 1800  # 30 minutes
        
        if "preferences" in memory_types:
            return base_ttl * 8  # 4 hours
        elif "recent_context" in memory_types:
            return base_ttl  # 30 minutes
        else:
            return base_ttl * 4  # 2 hours
```

This advanced memory architecture ensures comprehensive context management, preference learning, and cross-session continuity while maintaining the performance and isolation required for institutional-grade multi-user deployment.

---

## [Additional sections to be progressively added...]

**Next sections planned:**
- Frontend Architecture (Streamlit components, streaming patterns)
- Backend Architecture (FastAPI structure, Agno integration patterns)  
- Unified Project Structure (Poetry monorepo layout)
- Development Workflow (Local setup, testing strategies)
- Deployment Architecture (Local + cloud database patterns)
- Security and Performance (Agent-specific considerations)
- Testing Strategy (Agent validation frameworks)
- Coding Standards (Agno best practices)
- Error Handling Strategy (Agent error patterns)
- Monitoring and Observability (Agent performance tracking)

---

**🤖 Generated with [Claude Code](https://claude.ai/code)**

**Co-Authored-By: Claude <noreply@anthropic.com>**