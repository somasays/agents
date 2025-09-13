# Technology Stack

**Document Type:** Technical Architecture  
**Version:** 1.0  
**Last Updated:** 2025-09-11  
**Scope:** Market Regime Analysis Agent PoC

---

## Executive Summary

This document defines the technology stack for the Market Regime Analysis Agent PoC. The stack is deliberately minimal, focusing on proven technologies that enable rapid validation of Agno framework capabilities within a 2-week timeline.

**Core Principle:** Use boring technology where possible, exciting where necessary.

---

## Technology Decision Matrix

| Layer | Technology | Version | Rationale | Alternative Considered |
|-------|------------|---------|-----------|----------------------|
| **AI Framework** | Agno | ^1.0.0 | Only framework with required Memory/Reasoning patterns | LangChain (lacks persistence) |
| **LLM** | Claude Sonnet | 4.1 | Superior reasoning transparency | GPT-4 (less explainable) |
| **Frontend** | Streamlit | ^1.35.0 | Rapid development, built-in streaming | React (overkill for PoC) |
| **Database** | PostgreSQL | ^14.0 | ACID compliance for audit trails | SQLite (lacks production features) |
| **Language** | Python | ^3.11 | Agno native, ecosystem maturity | TypeScript (would require bridge) |
| **Package Manager** | Poetry | ^1.5.0 | Dependency resolution, virtual env | pip/venv (less robust) |

---

## Core Stack Components

### 1. Agno Framework (^1.0.0)

**Purpose:** Agent orchestration with built-in memory and reasoning

**Key Features Used:**
- Agent lifecycle management
- Persistent memory across sessions
- Reasoning chain transparency
- Tool coordination
- Streaming responses

**Configuration:**
```python
from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.db.postgres import PostgresDb

agent = Agent(
    name="Market Regime Analyst",
    model=Claude(id="claude-sonnet-4-20250514"),
    db=PostgresDb(db_url=DATABASE_URL),
    enable_user_memories=True,
    add_history_to_context=True,
    reasoning=True
)
```

**Why Agno:**
- Proven memory persistence patterns
- Native reasoning chain capture
- Production-ready tool integration
- Built-in streaming support
- Active maintenance and documentation

### 2. Claude Sonnet 4.1

**Purpose:** Primary reasoning engine for market analysis

**Integration:**
```python
from agno.models.anthropic import Claude

model = Claude(
    id="claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    max_tokens=4096,
    temperature=0.7
)
```

**Key Capabilities:**
- Complex multi-step reasoning
- Financial domain understanding
- Transparent decision explanations
- Consistent output formatting
- Low hallucination rates

**API Limits:**
- Rate limit: 1000 requests/minute
- Token limit: 200k tokens/minute
- Context window: 200k tokens

### 3. Streamlit (^1.35.0)

**Purpose:** Rapid UI development with built-in streaming support

**Core Components Used:**
- `st.chat_message()`: Native chat interface
- `st.chat_input()`: User input handling
- `st.session_state`: State management
- `st.empty()`: Progressive updates
- `st.sidebar`: Control panels

**Example Implementation:**
```python
import streamlit as st

st.set_page_config(
    page_title="Market Regime Analysis",
    layout="wide"
)

# Native chat interface
if prompt := st.chat_input("Ask about market regime..."):
    with st.chat_message("assistant"):
        # Direct streaming from Agno
        response = st.empty()
        for chunk in agent.run_stream(prompt):
            response.markdown(chunk)
```

**Why Streamlit:**
- 10x faster development than React
- Built-in WebSocket streaming
- Session state management
- Professional appearance out-of-box
- No frontend build process

### 4. PostgreSQL (^14.0)

**Purpose:** Persistent storage for sessions and reasoning chains

**Schema Design:**
```sql
-- Minimal schema for PoC validation
CREATE TABLE user_sessions (
    session_id UUID PRIMARY KEY,
    user_id TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE,
    conversation_context JSONB
);

CREATE TABLE market_analyses (
    analysis_id UUID PRIMARY KEY,
    session_id UUID REFERENCES user_sessions,
    query TEXT,
    response TEXT,
    reasoning_chain JSONB,
    confidence_score DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE
);
```

**Connection Management:**
```python
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

# Simple connection for PoC
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool  # No pooling for PoC
)
```

**Why PostgreSQL:**
- JSONB for flexible reasoning storage
- ACID compliance for audit trails
- UUID support for distributed IDs
- Timestamp precision for analysis
- Production-ready when needed

---

## Data Integration Layer

### 5. FRED API (Federal Reserve Economic Data)

**Purpose:** Official economic indicators

**Library:** `fredapi ^0.5.1`

**Key Indicators:**
```python
ECONOMIC_INDICATORS = {
    'UNRATE': 'Unemployment Rate',
    'CPIAUCSL': 'Consumer Price Index',
    'DGS10': '10-Year Treasury Rate',
    'DGS2': '2-Year Treasury Rate',
    'FEDFUNDS': 'Federal Funds Rate'
}
```

**Integration Pattern:**
```python
from fredapi import Fred

fred = Fred(api_key=os.getenv('FRED_API_KEY'))
unemployment = fred.get_series('UNRATE', limit=12)
```

### 6. YFinance (^0.2.28)

**Purpose:** Market data and volatility metrics

**Key Data Points:**
- VIX (volatility index)
- S&P 500 performance
- Sector ETF prices
- Market breadth indicators

**Usage Example:**
```python
import yfinance as yf

def get_market_volatility():
    vix = yf.Ticker("^VIX")
    return vix.history(period="1d")['Close'].iloc[-1]
```

### 7. DuckDuckGo Search (^6.1.0)

**Purpose:** News sentiment without API limits

**Integration:**
```python
from duckduckgo_search import DDGS

def search_market_news(query: str, max_results: int = 5):
    with DDGS() as ddgs:
        results = list(ddgs.news(query, max_results=max_results))
        return results
```

---

## Development Stack

### Package Management

**Poetry (^1.5.0)**
```toml
[tool.poetry]
name = "market-regime-analysis-poc"
version = "0.1.0"
description = "PoC for Agno framework validation"

[tool.poetry.dependencies]
python = "^3.11"
agno = "^1.0.0"
streamlit = "^1.35.0"
anthropic = "^0.30.0"
yfinance = "^0.2.28"
fredapi = "^0.5.1"
duckduckgo-search = "^6.1.0"
sqlalchemy = "^2.0.23"
psycopg2-binary = "^2.9.9"
python-dotenv = "^1.0.0"
pydantic = "^2.5.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
black = "^23.0.0"
isort = "^5.12.0"
flake8 = "^6.0.0"
mypy = "^1.5.0"
```

### Code Quality Tools

| Tool | Purpose | Configuration |
|------|---------|--------------|
| **Black** | Code formatting | Line length: 88 |
| **isort** | Import sorting | Black compatible |
| **flake8** | Linting | Ignore E203, W503 |
| **mypy** | Type checking | Strict mode for core |
| **pytest** | Testing | Async support enabled |

### Environment Management

**.env Configuration:**
```bash
# Required API Keys
ANTHROPIC_API_KEY=sk-ant-xxx
FRED_API_KEY=xxx

# Database
DATABASE_URL=postgresql://user:pass@localhost/market_poc

# Optional
STREAMLIT_THEME=light
LOG_LEVEL=INFO
ENABLE_DEEP_DIVE=true
```

---

## Deployment Stack (PoC)

### Local Development

**Requirements:**
- Python 3.11+
- PostgreSQL 14+
- 4GB RAM minimum
- 10GB disk space

**Setup Script:**
```bash
#!/bin/bash
# Quick setup for PoC development

# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Setup database
createdb market_regime_poc

# Run migrations
poetry run python scripts/setup_db.py

# Start application
poetry run streamlit run app.py
```

### Docker Option (Optional)

**docker-compose.yml:**
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db/poc
    depends_on:
      - db
  
  db:
    image: postgres:14
    environment:
      - POSTGRES_DB=poc
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## Performance Characteristics

### Expected Metrics

| Metric | Target | Current | Notes |
|--------|--------|---------|-------|
| **First Token Latency** | < 2s | 1.5s | Streamlit overhead included |
| **Full Analysis Time** | < 30s | 20-25s | Multiple tool calls |
| **Memory Usage** | < 500MB | 300MB | Per session |
| **Database Query** | < 100ms | 50ms | Simple queries only |
| **Concurrent Users** | 5+ | Not tested | PoC focus |

### Bottlenecks (Accepted for PoC)

1. **No Connection Pooling**: Direct DB connections
2. **Synchronous Tool Calls**: Sequential API requests
3. **No Caching Layer**: Fresh data every call
4. **Single Process**: Streamlit limitations
5. **No CDN**: Static assets served locally

---

## Integration Architecture

### Tool Coordination Flow

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit
    participant A as Agno Agent
    participant T as Tools
    participant D as Database
    
    U->>S: Query
    S->>A: agent.run(query)
    A->>D: Load context
    A->>T: Call FRED API
    A->>T: Call YFinance
    A->>T: Search news
    A->>A: Synthesize
    A->>D: Store reasoning
    A->>S: Stream response
    S->>U: Display
```

### Data Flow

```python
# Simplified data flow for PoC
class DataFlow:
    """
    User Query
        ↓
    Agno Agent (orchestration)
        ↓
    Tool Selection (autonomous)
        ↓
    Data Fetching (parallel where possible)
        ↓
    Reasoning Chain (transparent)
        ↓
    Response Generation (streaming)
        ↓
    Storage (PostgreSQL)
    """
```

---

## Security Considerations

### PoC Security (Implemented)

- Environment variables for secrets
- Parameterized SQL queries
- Input sanitization for display
- Error messages without stack traces

### Production Security (Deferred)

- OAuth/JWT authentication
- Rate limiting per user
- API key rotation
- Encrypted storage
- Network isolation
- WAF protection

---

## Monitoring & Observability

### PoC Monitoring (Basic)

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
```

### Production Monitoring (Future)

- APM integration (DataDog/New Relic)
- Structured logging (JSON)
- Distributed tracing
- Performance metrics
- Error tracking (Sentry)
- Custom dashboards

---

## Cost Analysis

### PoC Costs (Monthly Estimate)

| Service | Usage | Cost |
|---------|-------|------|
| **Claude API** | 100k tokens/day | $30 |
| **PostgreSQL** | Local/free tier | $0 |
| **FRED API** | Free tier | $0 |
| **YFinance** | Free | $0 |
| **DuckDuckGo** | Free | $0 |
| **Hosting** | Local dev | $0 |
| **Total** | - | **$30** |

### Production Costs (Projected)

| Service | Usage | Cost |
|---------|-------|------|
| **Claude API** | 10M tokens/day | $3,000 |
| **PostgreSQL** | RDS/Aurora | $200 |
| **Hosting** | ECS/Fargate | $150 |
| **CDN** | CloudFront | $50 |
| **Monitoring** | DataDog | $100 |
| **Total** | - | **$3,500** |

---

## Technology Roadmap

### Phase 1: PoC (Current)
- ✅ Agno framework validation
- ✅ Basic tool integration
- ✅ Streaming interface
- ✅ Memory persistence

### Phase 2: Enhanced PoC
- [ ] WebSocket optimization
- [ ] Response caching
- [ ] Advanced deep dive UI
- [ ] Multi-user support

### Phase 3: Production MVP
- [ ] FastAPI backend
- [ ] React frontend
- [ ] Redis caching
- [ ] Kubernetes deployment

### Phase 4: Scale
- [ ] Multi-agent orchestration
- [ ] GraphQL API
- [ ] Event streaming (Kafka)
- [ ] ML model serving

---

## Upgrade Paths

### Easy Upgrades (Drop-in)
- Streamlit → Gradio
- PostgreSQL → PostgreSQL 15
- Claude Sonnet → Claude Opus
- Local → Docker

### Medium Complexity
- Streamlit → FastAPI + React
- PostgreSQL → PostgreSQL + Redis
- Single agent → Multi-agent
- Synchronous → Async

### Major Refactors
- Python → TypeScript
- PostgreSQL → DynamoDB
- Agno → Custom framework
- Monolith → Microservices

---

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2025-09-11 | Choose Streamlit over React | 10x faster development |
| 2025-09-11 | PostgreSQL over SQLite | Production-ready features |
| 2025-09-11 | Agno over LangChain | Better memory patterns |
| 2025-09-11 | No caching layer | Simplicity for PoC |
| 2025-09-11 | No API backend | Direct integration faster |

---

## Conclusion

This technology stack is optimized for:

1. **Rapid Development**: 2-week PoC timeline
2. **Agno Validation**: Proving framework capabilities
3. **Simplicity**: Minimal moving parts
4. **Future-Friendly**: Clear upgrade paths

The stack deliberately chooses boring, proven technologies that enable focus on validating Agno's Memory, Storage, Reasoning, and Streaming capabilities without infrastructure complexity.

**Key Success Factor**: This stack can be operational in < 1 day, leaving 13 days for feature development and validation.