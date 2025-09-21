# Investment Flow Analysis Backend

Multi-agent investment analysis system using Agno v2 with economic indicators, fund flows, and advanced reasoning synthesis.

## Architecture

The system uses three specialized agents coordinated by a workflow:
- **EconAgent**: Analyzes macroeconomic indicators using FRED API
- **FlowsAgent**: Tracks fund flows and momentum using Alpha Vantage
- **SynthesisAgent**: Applies advanced reasoning to combine signals

## Setup

### 1. Install Dependencies

```bash
cd backend
poetry install
```

### 2. Configure Environment

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Required API keys:
- `OPENAI_API_KEY`: For GPT-4o agents
- `ANTHROPIC_API_KEY`: Optional, for Claude synthesis agent
- `FRED_API_KEY`: Get from https://fred.stlouisfed.org/docs/api/
- `ALPHA_VANTAGE_API_KEY`: Get from https://www.alphavantage.co/
- `EXA_API_KEY`: Optional, for market research

### 3. Run Analysis

Basic usage:
```bash
poetry run python main.py
```

With custom parameters:
```bash
poetry run python main.py \
  --regions US Europe Asia \
  --assets Equity Bonds \
  --econ-weight 0.4 \
  --scenario Recession
```

## CLI Options

- `--regions`: Geographic regions to analyze (default: US, Europe, Asia)
- `--assets`: Asset types to analyze (default: Equity, Bonds, Real Estate, Alternatives)
- `--econ-weight`: Weight for economic signals 0-1 (default: 0.3)
- `--scenario`: Apply scenario (None, Recession, PolicyChange, GeoShock)
- `--econ-only`: Use only economic signals
- `--flows-only`: Use only flow signals
- `--debug`: Enable debug logging

## Output

The system provides:

1. **Economic Outlook Table**: Growth, policy, and valuation scores
2. **Fund Flows Table**: Net flows, momentum, and strategy preferences
3. **Synthesis Table**: Weighted recommendations with reasoning
4. **Risk Matrix**: (Coming soon)

Results are displayed in rich formatted tables in the console.

## Project Structure

```
backend/
├── src/
│   ├── agents/         # Agent definitions
│   ├── tools/          # API tool wrappers
│   ├── workflows/      # Workflow coordinator
│   ├── schemas/        # Data models
│   ├── config/         # Settings management
│   └── utils/          # Logging and helpers
├── main.py             # CLI entry point
├── pyproject.toml      # Poetry configuration
└── .env               # Environment variables
```

## Development

### Running Tests

```bash
poetry run pytest
```

### Code Formatting

```bash
poetry run black src/
poetry run ruff check src/
```

### Type Checking

```bash
poetry run mypy src/
```

## Workflow Phases

1. **Economic Analysis**
   - Fetches data from FRED API
   - Analyzes growth, policy, valuation
   - Scores each region/asset combination

2. **Fund Flow Analysis**
   - Gets ETF flow data from Alpha Vantage
   - Calculates net flows and momentum
   - Identifies strategy preferences

3. **Advanced Synthesis**
   - Applies user-defined weights
   - Detects signal divergences
   - Applies scenario adjustments
   - Generates investment approaches

## Data Sources

- **FRED**: Federal Reserve Economic Data for macro indicators
- **Alpha Vantage**: ETF and fund flow proxies
- **yfinance**: Market data via Agno's built-in tools
- **EXA**: Market research and insights (optional)

## Notes

- The system uses mock data for EXA if no API key is provided
- Synthesis agent defaults to GPT-4o if Anthropic key is not available
- All data includes provenance tracking for transparency
- Execution typically takes 30-60 seconds depending on API response times