# Coding Standards

**Document Type:** Development Standards  
**Version:** 1.0  
**Last Updated:** 2025-09-11  
**Scope:** Market Regime Analysis Agent PoC

---

## Overview

This document defines the coding standards for the Market Regime Analysis Agent PoC. These standards ensure consistency, maintainability, and quality across the codebase while balancing pragmatism with the PoC timeline.

## General Principles

### Core Philosophy
- **Clarity over Cleverness**: Write code that is easy to understand
- **Consistency over Personal Preference**: Follow established patterns
- **Explicit over Implicit**: Be clear about intentions
- **Simplicity over Complexity**: Start simple, add complexity only when needed
- **Documentation as Code**: Keep documentation close to implementation

### PoC Balance
- Focus on validation over production polish
- Prioritize working code over perfect code
- Defer advanced patterns to future phases
- Accept technical debt for time-critical features

---

## Python Standards

### Code Style

#### PEP 8 Compliance
```python
# Follow PEP 8 with these specific interpretations:
# - Line length: 88 characters (Black default)
# - Imports: Grouped and alphabetically sorted
# - Docstrings: Google style for consistency
```

#### Import Organization
```python
# Standard library imports
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

# Third-party imports
import streamlit as st
from agno.agent import Agent
from agno.models.anthropic import Claude

# Local application imports
from agents.market_regime_agent import MarketRegimeAgent
from tools.fred_tools import FREDTools
from utils.helpers import format_confidence_score
```

### Naming Conventions

#### Variables and Functions
```python
# Use descriptive snake_case names
user_query = "What is the current market regime?"
confidence_score = 0.78

def analyze_market_regime(query: str) -> dict:
    """Analyze current market conditions."""
    pass

# Constants in UPPER_SNAKE_CASE
DEFAULT_CONFIDENCE_THRESHOLD = 0.75
MAX_RETRY_ATTEMPTS = 3
```

#### Classes
```python
# Use PascalCase for classes
class MarketRegimeAgent:
    """Agent for market regime analysis."""
    pass

class FREDEconomicTools:
    """Tools for FRED API integration."""
    pass
```

### Type Hints

#### Required Usage
```python
# Always use type hints for function signatures
def get_economic_indicators(
    indicators: List[str], 
    periods: int = 12
) -> Dict[str, float]:
    """Fetch economic indicators from FRED."""
    pass

# Use Optional for nullable values
def get_cached_data(key: str) -> Optional[dict]:
    """Retrieve cached data if available."""
    pass
```

### Documentation

#### Docstring Format
```python
def analyze_regime(
    query: str,
    criteria: Optional[dict] = None
) -> dict:
    """
    Analyze market regime based on query and criteria.
    
    Args:
        query: User's analysis query
        criteria: Optional analysis criteria override
        
    Returns:
        Dictionary containing regime classification and confidence
        
    Raises:
        ValueError: If query is empty
        ConnectionError: If external APIs are unavailable
    """
    pass
```

#### Inline Comments
```python
# Use comments to explain WHY, not WHAT
# Good: Calculate confidence using Bayesian approach for uncertainty
confidence = prior * likelihood / evidence

# Bad: Multiply prior by likelihood and divide by evidence
confidence = prior * likelihood / evidence
```

### Error Handling

#### Basic Pattern
```python
def fetch_market_data(symbol: str) -> dict:
    """Fetch market data with proper error handling."""
    try:
        # Attempt primary data source
        data = yfinance.get_data(symbol)
        return data
    except ConnectionError as e:
        # Log and attempt fallback
        logger.warning(f"YFinance unavailable: {e}")
        return fetch_cached_data(symbol)
    except Exception as e:
        # Unexpected errors should bubble up for PoC
        logger.error(f"Unexpected error fetching {symbol}: {e}")
        raise
```

### Async/Streaming

#### Streaming Pattern
```python
async def stream_analysis(query: str):
    """Stream analysis results progressively."""
    async for chunk in agent.run_stream(query):
        if chunk.content:
            yield chunk.content
        # Allow UI updates between chunks
        await asyncio.sleep(0)
```

---

## Agno Framework Standards

### Agent Configuration

#### Standard Setup
```python
class MarketRegimeAgent:
    def __init__(self, db_url: str, api_key: str):
        """Initialize with minimal required configuration."""
        self.db = PostgresDb(db_url=db_url)
        
        self.agent = Agent(
            name="Market Regime Analyst",
            model=Claude(
                id="claude-sonnet-4-20250514",
                api_key=api_key
            ),
            db=self.db,
            # Essential PoC capabilities only
            enable_user_memories=True,
            add_history_to_context=True,
            num_history_runs=10,
            reasoning=True,
            tools=self._get_tools(),
            instructions=MARKET_REGIME_PROMPT,
            markdown=True
        )
```

### Tool Integration

#### Tool Class Pattern
```python
from agno.tools import Toolkit

class FREDTools(Toolkit):
    def __init__(self):
        super().__init__(name="FRED Economic Data")
        self.fred = Fred(api_key=os.getenv('FRED_API_KEY'))
    
    def get_economic_indicators(
        self, 
        indicators: List[str]
    ) -> Dict[str, Any]:
        """
        Tool method following Agno conventions.
        
        Returns dict for agent consumption.
        """
        results = {}
        for indicator in indicators:
            try:
                value = self._fetch_indicator(indicator)
                results[indicator] = value
            except Exception as e:
                results[indicator] = {"error": str(e)}
        return results
```

---

## Streamlit Standards

### Application Structure

#### Main App Pattern
```python
def main():
    """Main Streamlit application entry."""
    # Page configuration first
    st.set_page_config(
        page_title="Market Regime Analysis PoC",
        page_icon="📈",
        layout="wide"
    )
    
    # Initialize session state
    init_session_state()
    
    # Render UI components
    render_header()
    render_chat_interface()
    render_sidebar_controls()

if __name__ == "__main__":
    main()
```

### Session State Management

#### State Initialization
```python
def init_session_state():
    """Initialize Streamlit session state."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "agent" not in st.session_state:
        st.session_state.agent = create_agent()
    
    if "analysis_criteria" not in st.session_state:
        st.session_state.analysis_criteria = get_default_criteria()
```

### UI Components

#### Component Functions
```python
def render_chat_message(role: str, content: str):
    """Render a single chat message."""
    with st.chat_message(role):
        if role == "assistant":
            # Parse for special formatting
            render_formatted_response(content)
        else:
            st.markdown(content)
```

---

## Database Standards

### SQL Conventions

#### Table Naming
```sql
-- Use snake_case for table and column names
CREATE TABLE user_sessions (
    session_id UUID PRIMARY KEY,
    user_id TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Use present tense for status/state columns
CREATE TABLE market_analyses (
    analysis_id UUID PRIMARY KEY,
    is_complete BOOLEAN DEFAULT FALSE,
    has_high_confidence BOOLEAN DEFAULT FALSE
);
```

### Query Patterns

#### Safe Query Construction
```python
def get_session_history(session_id: str, limit: int = 10) -> List[dict]:
    """Fetch session history with parameterized queries."""
    query = """
        SELECT * FROM market_analyses 
        WHERE session_id = %s
        ORDER BY created_at DESC
        LIMIT %s
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (session_id, limit))
        return cursor.fetchall()
```

---

## Testing Standards

### Test Structure

#### Test Organization
```python
# tests/test_agent.py
import pytest
from agents.market_regime_agent import MarketRegimeAgent

class TestMarketRegimeAgent:
    """Group related tests in classes."""
    
    def setup_method(self):
        """Setup before each test."""
        self.agent = create_test_agent()
    
    def test_basic_analysis(self):
        """Test basic regime analysis."""
        result = self.agent.analyze_regime("Current market?")
        assert "regime" in result
        assert result["confidence"] > 0
```

### Test Coverage

#### Minimum Coverage for PoC
- Core agent functionality: 80%
- Tool integrations: 70%
- UI components: Manual testing acceptable
- Database operations: 60%

---

## Code Review Checklist

### Pre-Commit Checks
- [ ] Code passes linting (`black`, `isort`, `flake8`)
- [ ] Type hints are present and correct
- [ ] Docstrings follow Google style
- [ ] No hardcoded credentials or secrets
- [ ] Error handling is appropriate

### Functionality Checks
- [ ] Code fulfills PoC requirements
- [ ] Agent integration follows Agno patterns
- [ ] Database queries are parameterized
- [ ] Streaming works without corruption

### Documentation Checks
- [ ] Complex logic has explanatory comments
- [ ] API changes are documented
- [ ] Configuration changes noted in `.env.example`

---

## Environment Management

### Configuration Standards

#### Environment Variables
```python
# config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Centralized configuration management."""
    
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
        if not cls.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is required")
```

---

## Git Workflow

### Commit Messages

#### Format
```
type: subject

body (optional)

footer (optional)
```

#### Examples
```
feat: add FRED economic indicators tool

- Implement get_economic_indicators method
- Add yield curve analysis
- Include basic error handling

fix: resolve streaming interruption on error

Streaming now continues gracefully when tool errors occur
```

### Branch Naming
- `main`: Stable PoC code
- `feature/tool-name`: New tool integrations
- `fix/issue-description`: Bug fixes
- `docs/document-name`: Documentation updates

---

## Performance Guidelines

### PoC Performance Targets
- Initial response: < 2 seconds
- Complete analysis: < 30 seconds
- Memory usage: < 500MB per session
- Database queries: < 100ms

### Optimization Defer List
These optimizations are intentionally deferred:
- Query result caching
- Connection pooling
- Response compression
- Background task processing
- CDN integration

---

## Security Considerations

### PoC Security Requirements
- Never commit API keys
- Sanitize user inputs for display
- Use parameterized database queries
- Log errors without sensitive data

### Deferred Security Features
- Authentication/authorization
- Rate limiting
- Input validation middleware
- Encrypted storage
- API key rotation

---

## Conclusion

These coding standards provide the foundation for consistent, maintainable code during the PoC phase. They prioritize:

1. **Agno Framework Patterns**: Follow cookbook examples exactly
2. **Simplicity**: Avoid premature optimization
3. **Clarity**: Make code self-documenting
4. **Pragmatism**: Ship working code within timeline

Remember: This is a PoC to validate Agno capabilities. Production-level standards will be implemented in future phases based on learnings from this implementation.