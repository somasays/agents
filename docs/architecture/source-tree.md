# Source Tree Structure

**Document Type:** Project Organization  
**Version:** 1.0  
**Last Updated:** 2025-09-11  
**Scope:** Market Regime Analysis Agent PoC

---

## Overview

This document defines the source tree structure for the Market Regime Analysis Agent PoC. The structure is deliberately flat and simple, optimized for rapid development and easy navigation during the 2-week PoC timeline.

## Project Root Structure

```
market_regime_analysis_poc/
├── app.py                          # Main Streamlit application entry point
├── pyproject.toml                  # Poetry dependency management
├── poetry.lock                     # Locked dependency versions
├── .env.example                    # Environment variables template
├── .env                           # Local environment variables (gitignored)
├── .gitignore                     # Git ignore patterns
├── README.md                      # Project overview and setup instructions
├── LICENSE                        # MIT License
│
├── agents/                        # Agent implementations
│   ├── __init__.py
│   ├── market_regime_agent.py    # Core market analysis agent
│   └── prompts.py                # Agent instruction prompts
│
├── tools/                         # External tool integrations  
│   ├── __init__.py
│   ├── fred_tools.py             # FRED API economic data tools
│   ├── market_tools.py           # YFinance market data tools
│   ├── news_tools.py             # DuckDuckGo news search tools
│   └── base_tools.py             # Base tool class and utilities
│
├── config/                        # Configuration management
│   ├── __init__.py
│   ├── settings.py               # Application settings and constants
│   └── database.py               # Database configuration
│
├── utils/                         # Utility functions
│   ├── __init__.py
│   ├── helpers.py                # General helper functions
│   ├── formatters.py             # Output formatting utilities
│   └── validators.py             # Input validation functions
│
├── models/                        # Data models and schemas
│   ├── __init__.py
│   ├── analysis.py               # Analysis result models
│   ├── session.py                # Session management models
│   └── schemas.py                # Pydantic schemas
│
├── db/                           # Database layer
│   ├── __init__.py
│   ├── connection.py             # Database connection management
│   ├── queries.py                # SQL query definitions
│   └── migrations/               # Database migrations
│       ├── 001_initial_schema.sql
│       └── 002_add_reasoning.sql
│
├── ui/                           # Streamlit UI components
│   ├── __init__.py
│   ├── chat.py                   # Chat interface components
│   ├── sidebar.py                # Sidebar control components
│   ├── deep_dive.py              # Deep dive exploration UI
│   └── styles.py                 # Custom CSS and styling
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py               # Pytest configuration
│   ├── test_agent.py             # Agent functionality tests
│   ├── test_tools.py             # Tool integration tests
│   ├── test_database.py          # Database operation tests
│   └── fixtures/                 # Test data fixtures
│       ├── sample_responses.json
│       └── mock_data.py
│
├── scripts/                      # Utility scripts
│   ├── setup_db.py              # Database initialization script
│   ├── seed_data.py             # Load sample data
│   └── validate_env.py          # Validate environment setup
│
├── docs/                         # Documentation
│   ├── architecture/            # Architecture documents
│   │   ├── coding-standards.md
│   │   ├── tech-stack.md
│   │   └── source-tree.md
│   ├── api/                     # API documentation
│   │   └── tool_interfaces.md
│   └── guides/                  # User guides
│       ├── quickstart.md
│       └── deployment.md
│
├── notebooks/                    # Jupyter notebooks for exploration
│   ├── data_exploration.ipynb
│   └── prompt_testing.ipynb
│
└── .github/                     # GitHub configuration
    ├── workflows/               # GitHub Actions
    │   └── ci.yml              # Continuous Integration
    └── ISSUE_TEMPLATE/         # Issue templates
        └── bug_report.md
```

---

## Directory Descriptions

### `/` (Root Directory)

**Purpose:** Project root containing entry point and configuration

**Key Files:**
- `app.py`: Main Streamlit application entry point
- `pyproject.toml`: Poetry dependency definitions
- `.env.example`: Template for required environment variables
- `README.md`: Project overview and setup instructions

**Example `app.py`:**
```python
"""Market Regime Analysis Agent PoC - Main Application"""
import streamlit as st
from agents.market_regime_agent import MarketRegimeAgent
from config.settings import Settings
from ui.chat import render_chat_interface
from ui.sidebar import render_sidebar_controls

def main():
    st.set_page_config(
        page_title="Market Regime Analysis PoC",
        page_icon="📈",
        layout="wide"
    )
    
    # Initialize
    Settings.validate()
    agent = MarketRegimeAgent()
    
    # Render UI
    render_sidebar_controls()
    render_chat_interface(agent)

if __name__ == "__main__":
    main()
```

### `/agents`

**Purpose:** Agent implementations and orchestration logic

**Key Components:**
- `market_regime_agent.py`: Core Agno agent wrapper
- `prompts.py`: System prompts and instructions

**Example Structure:**
```python
# agents/market_regime_agent.py
from agno.agent import Agent
from agno.models.anthropic import Claude
from tools.fred_tools import FREDTools

class MarketRegimeAgent:
    """Market regime analysis agent using Agno framework."""
    
    def __init__(self):
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """Initialize Agno agent with tools and configuration."""
        pass
    
    def analyze_regime(self, query: str) -> dict:
        """Perform market regime analysis."""
        pass
```

### `/tools`

**Purpose:** External API integrations and tool implementations

**Tool Pattern:**
```python
# tools/fred_tools.py
from agno.tools import Toolkit
from fredapi import Fred

class FREDTools(Toolkit):
    """Federal Reserve Economic Data tools."""
    
    def __init__(self):
        super().__init__(name="FRED Economic Data")
        self.fred = Fred(api_key=os.getenv('FRED_API_KEY'))
    
    def get_economic_indicators(self, indicators: List[str]) -> dict:
        """Fetch economic indicators from FRED."""
        pass
```

### `/config`

**Purpose:** Centralized configuration management

**Key Files:**
- `settings.py`: Application settings and environment variables
- `database.py`: Database connection configuration

**Example `settings.py`:**
```python
# config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application configuration."""
    
    # API Keys
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    FRED_API_KEY = os.getenv("FRED_API_KEY")
    
    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://localhost/market_regime_poc"
    )
    
    # Feature Flags
    ENABLE_DEEP_DIVE = os.getenv("ENABLE_DEEP_DIVE", "true").lower() == "true"
    
    @classmethod
    def validate(cls):
        """Validate required configuration."""
        required = ["ANTHROPIC_API_KEY", "FRED_API_KEY"]
        for key in required:
            if not getattr(cls, key):
                raise ValueError(f"{key} is required")
```

### `/utils`

**Purpose:** Shared utility functions

**Common Utilities:**
```python
# utils/formatters.py
def format_confidence_score(score: float) -> str:
    """Format confidence score for display."""
    percentage = score * 100
    if percentage >= 80:
        return f"🟢 {percentage:.1f}% (High)"
    elif percentage >= 60:
        return f"🟡 {percentage:.1f}% (Medium)"
    else:
        return f"🔴 {percentage:.1f}% (Low)"
```

### `/models`

**Purpose:** Data models and Pydantic schemas

**Example Models:**
```python
# models/analysis.py
from pydantic import BaseModel
from typing import Optional, List, Dict

class MarketRegime(BaseModel):
    """Market regime classification result."""
    regime: str  # "growth", "recession", "recovery", "expansion"
    confidence: float  # 0.0 to 1.0
    indicators: Dict[str, float]
    reasoning: List[str]
    timestamp: str
```

### `/db`

**Purpose:** Database abstraction layer

**Database Structure:**
```python
# db/queries.py
STORE_ANALYSIS = """
    INSERT INTO market_analyses 
    (session_id, query, response, reasoning_chain, confidence_score)
    VALUES (%s, %s, %s, %s, %s)
    RETURNING analysis_id
"""

GET_SESSION_HISTORY = """
    SELECT * FROM market_analyses
    WHERE session_id = %s
    ORDER BY created_at DESC
    LIMIT %s
"""
```

### `/ui`

**Purpose:** Streamlit UI components

**Component Organization:**
```python
# ui/chat.py
import streamlit as st

def render_chat_interface(agent):
    """Render the main chat interface."""
    if prompt := st.chat_input("Ask about market regime..."):
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            response_container = st.empty()
            for chunk in agent.stream_analysis(prompt):
                response_container.markdown(chunk)
```

### `/tests`

**Purpose:** Test suite using pytest

**Test Structure:**
```python
# tests/test_agent.py
import pytest
from agents.market_regime_agent import MarketRegimeAgent

class TestMarketRegimeAgent:
    def setup_method(self):
        """Setup test agent."""
        self.agent = MarketRegimeAgent()
    
    def test_basic_analysis(self):
        """Test basic regime analysis."""
        result = self.agent.analyze_regime("Current market?")
        assert "regime" in result
```

### `/scripts`

**Purpose:** Utility scripts for setup and maintenance

**Setup Script Example:**
```python
# scripts/setup_db.py
"""Initialize database schema."""
import psycopg2
from config.database import DATABASE_URL

def setup_database():
    """Create tables and indexes."""
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    # Read and execute migrations
    with open('db/migrations/001_initial_schema.sql') as f:
        cursor.execute(f.read())
    
    conn.commit()
    print("✅ Database setup complete")

if __name__ == "__main__":
    setup_database()
```

### `/docs`

**Purpose:** Project documentation

**Documentation Structure:**
- `architecture/`: Technical architecture documents
- `api/`: Tool and API documentation
- `guides/`: User and deployment guides

### `/notebooks`

**Purpose:** Jupyter notebooks for exploration and testing

**Use Cases:**
- Prompt engineering experiments
- Data exploration
- Tool testing
- Response analysis

---

## File Naming Conventions

### Python Files
- Use snake_case: `market_regime_agent.py`
- Test files prefix with `test_`: `test_agent.py`
- Config files are singular: `settings.py` not `settings_config.py`

### Documentation
- Use kebab-case: `coding-standards.md`
- README files uppercase: `README.md`
- Guides lowercase: `quickstart.md`

### SQL Files
- Migration files numbered: `001_initial_schema.sql`
- Use underscores: `add_reasoning_chain.sql`

---

## Import Structure

### Standard Import Order
```python
# Standard library imports
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

# Third-party imports
import streamlit as st
from agno.agent import Agent
from pydantic import BaseModel

# Local application imports
from agents.market_regime_agent import MarketRegimeAgent
from tools.fred_tools import FREDTools
from config.settings import Settings
```

### Relative vs Absolute Imports
```python
# Within same package - use relative
from .prompts import MARKET_REGIME_PROMPT
from .base_tools import BaseTool

# Cross-package - use absolute
from agents.market_regime_agent import MarketRegimeAgent
from tools.fred_tools import FREDTools
```

---

## Configuration Files

### `.env.example`
```bash
# Required API Keys
ANTHROPIC_API_KEY=sk-ant-xxx
FRED_API_KEY=xxx

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/market_poc

# Optional Settings
LOG_LEVEL=INFO
ENABLE_DEEP_DIVE=true
STREAMLIT_THEME=light
```

### `pyproject.toml`
```toml
[tool.poetry]
name = "market-regime-analysis-poc"
version = "0.1.0"
description = "Market Regime Analysis Agent PoC"

[tool.poetry.dependencies]
python = "^3.11"
agno = "^1.0.0"
streamlit = "^1.35.0"

[tool.black]
line-length = 88

[tool.isort]
profile = "black"
```

### `.gitignore`
```
# Environment
.env
*.env.local

# Python
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.mypy_cache/

# Virtual Environment
venv/
.venv/

# IDE
.vscode/
.idea/
*.swp

# Database
*.db
*.sqlite

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db
```

---

## Development Workflow

### Adding New Features

1. **New Tool Integration**
   ```
   tools/
   └── new_tool.py  # Create new tool class
   ```

2. **New UI Component**
   ```
   ui/
   └── new_component.py  # Create Streamlit component
   ```

3. **New Model**
   ```
   models/
   └── new_model.py  # Define Pydantic model
   ```

### Testing Structure
```
tests/
├── test_new_feature.py  # Unit tests
└── fixtures/
    └── new_feature_data.json  # Test data
```

---

## Build and Deploy

### Local Development
```bash
# Install dependencies
poetry install

# Run application
poetry run streamlit run app.py

# Run tests
poetry run pytest

# Format code
poetry run black .
poetry run isort .
```

### Docker Structure
```
market_regime_analysis_poc/
├── Dockerfile
├── docker-compose.yml
└── .dockerignore
```

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml poetry.lock ./
RUN pip install poetry && \
    poetry config virtualenvs.create false && \
    poetry install --no-dev

COPY . .

CMD ["streamlit", "run", "app.py"]
```

---

## Best Practices

### Module Organization
1. **Single Responsibility**: Each module has one clear purpose
2. **Flat Structure**: Avoid deep nesting for PoC
3. **Clear Dependencies**: Tools don't import from UI
4. **Testable Design**: Keep business logic separate from UI

### File Size Guidelines
- Python files: < 500 lines
- Test files: < 300 lines
- Config files: < 100 lines
- SQL files: < 200 lines

### Documentation Requirements
- Each directory has clear purpose
- Complex modules have docstrings
- Configuration has inline comments
- Tests document expected behavior

---

## Anti-Patterns to Avoid

### ❌ Don't Do This
```python
# Circular imports
from agents.market_regime_agent import MarketRegimeAgent
from tools.fred_tools import FREDTools  # FREDTools imports MarketRegimeAgent

# Deep nesting
src/app/features/analysis/tools/economic/fred/indicators.py

# Mixed concerns
ui/agent_with_database_and_tools.py  # UI, logic, and data in one file
```

### ✅ Do This Instead
```python
# Clear dependency direction
tools/base_tools.py  # Base class
tools/fred_tools.py  # Inherits from base

# Flat structure
tools/fred_tools.py

# Separated concerns
ui/chat.py          # UI only
agents/market.py    # Logic only
db/queries.py       # Data only
```

---

## Migration Path to Production

### Phase 1: Current PoC Structure
- Simple, flat organization
- Direct Streamlit integration
- Minimal abstraction

### Phase 2: Enhanced Structure
```
Add:
├── api/            # FastAPI backend
├── frontend/       # React application
├── services/       # Business logic layer
└── middleware/     # Authentication, logging
```

### Phase 3: Microservices
```
Split into:
├── agent-service/
├── data-service/
├── ui-service/
└── api-gateway/
```

---

## Conclusion

This source tree structure provides:

1. **Clarity**: Clear organization and purpose
2. **Simplicity**: Flat structure for rapid development
3. **Scalability**: Clear paths for growth
4. **Maintainability**: Separated concerns and testability

The structure is optimized for the 2-week PoC timeline while providing a solid foundation for future production development.