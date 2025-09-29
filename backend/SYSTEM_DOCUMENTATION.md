# Investment Flow Analysis System - Comprehensive Documentation

## System Overview

The Investment Flow Analysis System is a sophisticated multi-agent investment analysis platform that combines economic indicators, fund flows, and advanced AI reasoning to generate actionable investment recommendations. Built on the Agno v2 framework, it leverages specialized AI agents to analyze market conditions across multiple regions and asset classes.

## Core Purpose

This system helps investment professionals make data-driven decisions by:
- Analyzing macroeconomic indicators from authoritative sources
- Tracking fund flows and investor sentiment
- Synthesizing complex signals using advanced AI reasoning
- Providing weighted recommendations with transparent justifications
- Supporting scenario analysis for different market conditions

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                      User Interface (CLI)                    │
│                         (main.py)                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│              Investment Workflow Coordinator                 │
│               (investment_workflow.py)                       │
└──────┬───────────────┬───────────────┬─────────────────────┘
       │               │               │
┌──────▼──────┐ ┌──────▼──────┐ ┌──────▼──────┐
│  EconAgent  │ │ FlowsAgent  │ │ Synthesis   │
│             │ │             │ │   Agent     │
└──────┬──────┘ └──────┬──────┘ └──────┬──────┘
       │               │               │
┌──────▼───────────────▼───────────────▼─────────────────────┐
│                   Knowledge Manager (RAG)                   │
│                    (LanceDB + OpenAI)                      │
└─────────────────────────────────────────────────────────────┘
       │               │               │               │
┌──────▼──────┐ ┌──────▼──────┐ ┌──────▼──────┐ ┌──────▼──────┐
│  FRED API   │ │  YFinance   │ │   Exa API   │ │ Alpha Vantage│
│  (Economic) │ │   (Flows)   │ │  (Research) │ │   (Market)   │
└─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘
```

### Key Technologies

- **Agno v2 Framework**: Agent orchestration and workflow management
- **LanceDB**: Vector database for knowledge retrieval (RAG)
- **OpenAI GPT-4**: Agent reasoning for economic and flow analysis
- **Claude Opus 4.1**: Advanced synthesis and reasoning
- **Rich Console**: Enhanced CLI visualization

## Agent Architecture

### 1. EconAgent (Economic Analysis)
- **Purpose**: Analyzes macroeconomic conditions
- **Data Sources**: FRED API (Federal Reserve Economic Data)
- **Key Metrics**:
  - Growth indicators (GDP, employment, industrial production)
  - Policy stance (interest rates, monetary policy)
  - Valuation metrics (P/E ratios, yield spreads)
- **Output**: Economic scores (0-100) for each region/asset combination

### 2. FlowsAgent (Fund Flow Analysis)
- **Purpose**: Tracks investment flows and momentum
- **Data Sources**: YFinance, Alpha Vantage (backup)
- **Key Metrics**:
  - 6-month net flows in billions
  - Momentum indicators (-1, 0, 1)
  - Strategy preferences (growth, value, income)
- **Output**: Flow scores (0-100) for each region/product type

### 3. SynthesisAgent (Advanced Reasoning)
- **Purpose**: Combines signals using sophisticated analysis
- **Capabilities**:
  - Weighted signal combination
  - Divergence detection
  - Regime recognition
  - Scenario adjustments
  - Non-linear risk assessment
- **Output**: Final investment recommendations with data-driven reasoning

## Data Flow

### 1. Input Phase
```python
WorkflowInput:
  - regions: ["US", "Europe", "Asia"]
  - asset_types: ["Equity", "Bonds", "Real Estate", "Alternatives"]
  - weights: {"econ": 0.3, "flows": 0.7}
  - scenario: "None" | "Recession" | "PolicyChange" | "GeoShock"
  - toggles: {"econOnly": false, "flowsOnly": false}
```

### 2. Parallel Processing
- EconAgent and FlowsAgent execute concurrently
- Each agent queries relevant APIs
- Results stored in knowledge base for RAG retrieval

### 3. Knowledge Accumulation
- Tool responses captured with metadata
- Agent outputs indexed for semantic search
- Provenance tracking for all data points

### 4. Synthesis Phase
- SynthesisAgent queries knowledge base
- Retrieves both aggregated scores and raw data
- Applies weighted calculations and scenarios
- Generates recommendations with citations

### 5. Output Generation
```python
Agent1Output:
  - econ_table: List[EconRow]
  - flow_table: List[FlowRow]
  - synthesis_table: List[SynthesisRow]
  - execution_metadata: timing, run_id, configuration
```

## Scenario Analysis

### Base Scenario (None)
- Standard weighted combination of signals
- No special adjustments applied

### Recession Scenario
- **Equity**: -20% score adjustment, favor defensive sectors
- **Bonds**: +15% score adjustment, prefer government/IG
- **Real Estate**: -25% score adjustment
- **Alternatives**: +10% score adjustment (safe haven)

### Policy Change Scenario
- Rate-sensitive adjustments
- Equity: -10% if hawkish policy
- Bonds: Inverse relationship with rate direction
- Real Estate: -15% if rising rates
- Alternatives: Neutral to slight positive

### GeoShock Scenario
- US assets: +10% (flight to quality)
- Emerging markets: -20%
- Gold/Commodities: +15%

## Knowledge Management (RAG)

### Vector Database Structure
- **Technology**: LanceDB with OpenAI embeddings
- **Indexing**: Semantic search on tool responses and agent outputs
- **Metadata**: Region, asset type, timestamp, source

### Context Engineering
- Tool responses automatically captured
- Agent outputs preserved with scores
- Rich metadata for filtered retrieval
- Citation tracking for transparency

## API Integrations

### FRED API
- **Purpose**: Economic indicators
- **Key Series**: GDPC1 (GDP), UNRATE (unemployment), CPIAUCSL (inflation)
- **Update Frequency**: Daily/Monthly depending on series

### YFinance
- **Purpose**: ETF prices and implied flows
- **Key Tickers**: SPY, AGG, IYR, QAI
- **Calculation**: Price * volume changes as flow proxy

### Alpha Vantage (Backup)
- **Purpose**: Alternative market data source
- **Coverage**: Global equities, forex, crypto
- **Rate Limits**: 5 calls/minute (free tier)

### Exa API (Optional)
- **Purpose**: Market research and news
- **Features**: Neural search for investment insights
- **Fallback**: Mock data if API key not provided

## Scoring Methodology

### Economic Score Calculation
```python
growth_weight = 0.4
policy_weight = 0.3
valuation_weight = 0.3

econ_score = (growth * growth_weight +
              policy * policy_weight +
              valuation * valuation_weight)
```

### Flow Score Calculation
```python
flow_magnitude = abs(net_flows_6m) / max_expected_flow
momentum_factor = 1.2 if momentum == 1 else 0.8 if momentum == -1 else 1.0

flow_score = min(100, flow_magnitude * momentum_factor * 100)
```

### Final Score Synthesis
```python
if econ_only:
    final_score = econ_score
elif flows_only:
    final_score = flow_score
else:
    final_score = (econ_score * weights["econ"] +
                   flow_score * weights["flows"])

# Apply scenario adjustments
final_score = apply_scenario_adjustments(final_score, scenario, asset_type)
```

## Investment Approaches

Based on final scores, the system recommends:

- **80-100**: "growth" - Aggressive positioning, high conviction
- **65-80**: "quality" - Quality growth focus, selective opportunities
- **50-65**: "income" - Yield focus with stability
- **35-50**: "passive" - Index/neutral positioning
- **20-35**: "hedged" - Defensive with downside protection
- **0-20**: "duration" - Flight to quality, long duration bonds

## Configuration

### Environment Variables (.env)
```bash
# AI Model APIs
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here  # Optional

# Data Provider APIs
FRED_API_KEY=your_key_here
ALPHA_VANTAGE_API_KEY=your_key_here
EXA_API_KEY=your_key_here  # Optional

# Model Selection
ECON_MODEL=claude-3-7-sonnet-latest
FLOWS_MODEL=claude-3-7-sonnet-latest
SYNTHESIS_MODEL=claude-opus-4-1-20250805
```

### Command Line Options
```bash
python main.py \
  --regions US Europe Asia \
  --assets Equity Bonds \
  --econ-weight 0.4 \
  --scenario Recession \
  --stream  # Enable streaming output
```

## Performance Characteristics

### Execution Times
- **Typical Run**: 30-60 seconds
- **Phase Breakdown**:
  - Economic Analysis: 10-20 seconds
  - Flow Analysis: 10-20 seconds
  - Synthesis: 15-25 seconds

### Resource Usage
- **Memory**: ~500MB typical
- **CPU**: Minimal (API-bound)
- **Storage**: ~100MB for knowledge base

### Rate Limits
- **FRED**: 120 requests/minute
- **Alpha Vantage**: 5 requests/minute (free)
- **OpenAI**: Based on tier
- **Anthropic**: Based on tier

## Error Handling

### Retry Logic
- Automatic retry with exponential backoff
- Fallback to cached data when available
- Graceful degradation for optional services

### Logging
- Structured logging with context
- Debug mode for troubleshooting
- Performance metrics tracking

## Security Considerations

### API Key Management
- Keys stored in .env file (gitignored)
- No hardcoded credentials
- Optional encryption at rest

### Data Privacy
- Local knowledge base storage
- No PII in analysis data
- Configurable data retention

## Future Enhancements

### Planned Features
1. **Risk Matrix**: Comprehensive risk assessment
2. **Real-time Streaming**: WebSocket updates
3. **Web Dashboard**: Interactive visualization
4. **Backtesting**: Historical performance analysis
5. **Custom Indicators**: User-defined metrics

### Integration Roadmap
- Bloomberg Terminal integration
- Refinitiv Eikon connectivity
- Custom data source adapters
- Export to portfolio management systems

## Usage Examples

### Basic Analysis
```bash
poetry run python main.py
```

### Recession Scenario with Custom Weights
```bash
poetry run python main.py \
  --scenario Recession \
  --econ-weight 0.5 \
  --regions US Europe
```

### Flow-Only Analysis
```bash
poetry run python main.py \
  --flows-only \
  --assets Equity Bonds
```

### Debug Mode with Streaming
```bash
poetry run python main.py \
  --debug \
  --stream \
  --scenario PolicyChange
```

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Verify .env file exists and contains valid keys
   - Check API key permissions and quotas

2. **Timeout Errors**
   - Increase timeout in settings.py
   - Check network connectivity
   - Verify API service status

3. **No Results Generated**
   - Enable debug logging
   - Check agent prompts in workflow
   - Verify data source availability

4. **Knowledge Base Errors**
   - Clear cache: `rm -rf tmp/lancedb`
   - Rebuild embeddings
   - Check OpenAI API quota

## Developer Guide

### Adding New Agents
```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

def create_custom_agent(knowledge=None):
    return Agent(
        name="Custom Agent",
        model=OpenAIChat(id="gpt-4o-mini"),
        output_schema=CustomOutput,
        knowledge=knowledge,
        instructions="Your instructions here"
    )
```

### Adding New Tools
```python
from agno.tools.tool import Tool

class CustomTool(Tool):
    def __init__(self):
        super().__init__(
            name="Custom Tool",
            description="Tool description"
        )

    async def run(self, query: str):
        # Implementation
        return response
```

### Extending Scenarios
```python
# In synthesis_agent.py
SCENARIO_ADJUSTMENTS = {
    "CustomScenario": {
        "Equity": -0.15,
        "Bonds": 0.20,
        "Real Estate": -0.10,
        "Alternatives": 0.05
    }
}
```

## Conclusion

The Investment Flow Analysis System represents a sophisticated approach to investment decision-making, combining multiple data sources, advanced AI reasoning, and transparent methodology. Its modular architecture allows for easy extension and customization while maintaining robust performance and reliability.

For questions or contributions, please refer to the project repository and documentation.