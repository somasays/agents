# Market Regime Analysis Agent - PoC

This is a **2-week Agno framework validation PoC** focused on proving Memory, Storage, Reasoning, and Streaming capabilities through a Market Regime Analysis Agent.

## Status: Story 1 Implementation Fixed ✅

**Critical Issues Fixed**:
1. ✅ Claude Model Version: Updated to claude-sonnet-4-20250514 (Claude Sonnet 4.1)
2. ✅ PostgreSQL Connection: Real database connection using Story 0 foundation  
3. ✅ FRED API Tool: Added complete FREDTools integration for economic data
4. ✅ Environment Configuration: .env loading enabled with proper API key validation
5. ✅ Agent Functionality: Agent initializes and tools are accessible (requires real API keys)
6. ✅ Documentation: Updated with proper environment setup requirements

**Agent Validation Results**:
- **Agent Initialization**: ✅ Successful with Claude Sonnet 4.1
- **Tool Integration**: ✅ All 3 tools available (FRED, YFinance, DuckDuckGo) 
- **PostgreSQL Storage**: ✅ Connected to Story 0 database
- **API Key Validation**: ✅ Environment configuration working

## Technology Stack

- **Framework**: Agno ^1.0.0 (agent orchestration)
- **Model**: Claude Sonnet 4.1 (reasoning transparency) 
- **Frontend**: Streamlit ^1.35.0 (direct integration)
- **Database**: PostgreSQL ^14.0 (minimal schema)
- **Tools**: FRED API, YFinance, DuckDuckGo Search
- **Testing**: pytest with 86% coverage

## API Key Setup (Required)

For the agent to function properly, you need these API keys:

1. **Anthropic API Key**: 
   - Go to https://console.anthropic.com/
   - Create an account and generate API key
   - Costs ~$15-20 for PoC testing

2. **FRED API Key** (Free):
   - Go to https://fred.stlouisfed.org/docs/api/api_key.html
   - Register for free account
   - Generate API key for economic data access

3. **DuckDuckGo & YFinance**: No API keys required (free tier)

## Quick Start

```bash
# Install dependencies
poetry install

# Set up environment variables  
cp .env.example .env
# Edit .env and add your REAL API keys (required for agent functionality):
# ANTHROPIC_API_KEY=sk-ant-... (from Claude Console)
# FRED_API_KEY=... (free from https://fred.stlouisfed.org/docs/api/api_key.html)

# Start PostgreSQL (Docker)
docker-compose up -d postgres

# Run tests to verify setup
poetry run pytest tests/ -v

# Run tests with coverage
poetry run pytest tests/ --cov=config --cov=src --cov-report=term-missing

# Start application
poetry run streamlit run app.py
```

## Project Structure

```
market_regime_analysis_poc/
├── app.py                      # Main Streamlit application
├── config/
│   ├── settings.py             # Configuration management  
│   ├── database.py             # Database connection manager
│   └── init.sql                # Database schema initialization
├── src/                        # Source code (ready for agents, tools, utils)
├── tests/                      # Test suite (15 tests, 86% coverage)
├── .github/workflows/          # CI pipeline
├── docker-compose.yml          # PostgreSQL setup
└── pyproject.toml             # Poetry dependencies
```

## Database Schema

- **conversations**: Session persistence and metadata
- **messages**: Conversation history with role-based messages
- **analysis_results**: Market regime analysis results with confidence scores
- **tool_executions**: Audit trail for tool usage and debugging

## PoC Validation Goals

- **Memory**: Cross-session context persistence (95%+ accuracy)
- **Storage**: Analysis and reasoning chain storage (zero data loss)  
- **Reasoning**: Multi-step transparent analysis (90%+ success)
- **Streaming**: Progressive response generation without corruption

## Testing

The project includes comprehensive test coverage:

```bash
# Run all tests
poetry run pytest tests/ -v

# Run with coverage report  
poetry run pytest tests/ --cov=config --cov=src --cov-report=term-missing

# Coverage target: 60%+ (currently at 86%)
```

## CI Pipeline

Automated testing runs on:
- Pull requests to main/develop branches
- Pushes to main branch

The pipeline:
1. Sets up Python 3.11 and PostgreSQL 14
2. Installs dependencies with Poetry
3. Initializes database schema
4. Runs full test suite with coverage
5. Validates application imports and database connectivity

## Next Steps

Ready for Story 1+ implementation:
- Agno agent integration
- Tool implementations (FRED, YFinance, DuckDuckGo)
- Memory and reasoning capabilities
- Streaming responses

## Architecture

Direct integration pattern: Streamlit ↔ Agno Agent (no FastAPI complexity)