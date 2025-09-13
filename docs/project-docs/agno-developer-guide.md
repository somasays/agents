# Agno Developer Guide

**Document Type:** Technical Guidelines  
**Version:** 1.0  
**Last Updated:** 2025-09-11  
**Scope:** Market Regime Analysis Agent PoC

---

## Overview

This guide provides technical guidelines and patterns for developing with the Agno framework in the Market Regime Analysis Agent PoC. It consolidates architecture decisions, coding standards, and best practices specific to this project.

## Quick Reference

### Core Architecture Documents
- **PRD.md**: Product requirements and PoC validation criteria
- **architecture/architecture-poc.md**: Streamlined PoC architecture
- **architecture/coding-standards.md**: Python and Agno coding standards
- **architecture/tech-stack.md**: Technology decisions and rationale
- **architecture/source-tree.md**: Project structure and organization

### Key Technical Decisions
- **Framework**: Agno ^1.0.0 for agent orchestration
- **Model**: Claude Sonnet 4.1 for reasoning transparency
- **Frontend**: Streamlit ^1.35.0 for rapid development
- **Database**: PostgreSQL ^14.0 for ACID compliance
- **Architecture**: Direct Streamlit ↔ Agno integration (no FastAPI)

## Agno Framework Patterns

### Agent Configuration
```python
from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.db.postgres import PostgresDb

class MarketRegimeAgent:
    def __init__(self, db_url: str, anthropic_api_key: str):
        self.db = PostgresDb(db_url=db_url)
        
        self.agent = Agent(
            name="Market Regime Analyst",
            model=Claude(id="claude-sonnet-4-20250514", api_key=anthropic_api_key),
            db=self.db,
            # PoC-specific configuration
            enable_user_memories=True,      # Cross-session validation
            add_history_to_context=True,    # Context persistence
            num_history_runs=10,            # Sufficient for PoC
            reasoning=True,                 # Native transparency
            tools=self._get_tools(),
            instructions=MARKET_REGIME_PROMPT,
            markdown=True
        )
```

### Tool Integration
```python
from agno.tools import Toolkit

class FREDTools(Toolkit):
    def __init__(self):
        super().__init__(name="FRED Economic Data")
        self.fred = Fred(api_key=os.getenv('FRED_API_KEY'))
    
    def get_economic_indicators(self, indicators: List[str]) -> Dict[str, Any]:
        """PoC-focused tool method - minimal error handling"""
        results = {}
        for indicator in indicators:
            try:
                series = self.fred.get_series(indicator, limit=1)
                results[indicator] = {
                    'value': float(series.iloc[-1]) if not series.empty else None,
                    'date': str(series.index[-1]) if not series.empty else None
                }
            except Exception as e:
                results[indicator] = {'error': str(e)}
        return results
```

### Streaming Implementation
```python
def stream_analysis(self, query: str):
    """Direct streaming from Agno agent"""
    for chunk in self.agent.run(query, stream=True):
        if hasattr(chunk, 'content') and chunk.content:
            yield chunk.content
```

## PoC-Specific Guidelines

### Memory & Storage Validation
- **Cross-session memory**: Use `enable_user_memories=True`
- **Context persistence**: Use `add_history_to_context=True`
- **Reasoning chains**: Leverage Agno's built-in reasoning capture
- **Database schema**: Minimal tables (see architecture-poc.md)

### Tool Coordination
- **FRED API**: Economic indicators (unemployment, inflation, yield curve)
- **YFinance**: Market data and volatility (VIX, S&P 500)
- **DuckDuckGo**: News search for sentiment analysis
- **Agent-driven selection**: Let agent choose tools based on context

### Quality Standards (PoC-Balanced)
- **Testing**: Basic unit tests, focus on integration
- **Error Handling**: Graceful degradation, not production-level
- **Performance**: < 10s for complex analysis (relaxed for PoC)
- **Code Quality**: Follow coding-standards.md but prioritize working code

### Streamlit Integration
```python
# Direct integration pattern (no FastAPI)
import streamlit as st

def main():
    st.set_page_config(
        page_title="Market Regime Analysis PoC",
        page_icon="📈",
        layout="wide"
    )
    
    # Initialize agent
    if "agent" not in st.session_state:
        st.session_state.agent = MarketRegimeAgent()
    
    # Chat interface with streaming
    if prompt := st.chat_input("Ask about market regime..."):
        with st.chat_message("assistant"):
            response_container = st.empty()
            full_response = ""
            
            for chunk in st.session_state.agent.stream_analysis(prompt):
                full_response += chunk
                response_container.markdown(full_response + "▌")
            
            response_container.markdown(full_response)
```

## Development Workflow

### Phase-Based Approach
1. **Foundation (Days 1-3)**: Agent setup, basic tools, Streamlit interface
2. **Validation (Days 4-8)**: Memory, reasoning, streaming validation
3. **Polish (Days 9-14)**: Deep dive features, demo preparation

### Quality Gates (PoC-Focused)
- **Functionality**: Core workflows complete without crashes
- **Memory**: Cross-session context persistence demonstrated
- **Reasoning**: Multi-step analysis chains visible and logical
- **Streaming**: Progressive response generation functional

### Testing Strategy
- **Unit Tests**: Basic tool integration and agent initialization
- **Integration Tests**: End-to-end workflows with real APIs
- **Manual Testing**: Portfolio manager user acceptance scenarios
- **Performance**: Response times under PoC targets (< 10s)

## Common Patterns

### Environment Configuration
```python
from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    FRED_API_KEY = os.getenv("FRED_API_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/poc_db")
    
    @classmethod
    def validate(cls):
        required = ["ANTHROPIC_API_KEY", "FRED_API_KEY"]
        for key in required:
            if not getattr(cls, key):
                raise ValueError(f"{key} is required")
```

### Error Handling (PoC-Appropriate)
```python
def analyze_regime(self, query: str) -> str:
    """Main analysis with basic error handling"""
    try:
        return self.agent.run(query)
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        return f"Analysis temporarily unavailable: {str(e)}"
```

### Database Operations
```python
# Use Agno's built-in PostgreSQL integration
# Minimal custom schema for PoC validation
CREATE TABLE market_analyses (
    analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID,
    query TEXT NOT NULL,
    response TEXT NOT NULL,
    confidence_score DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

## Architecture Compliance

### Validation Focus
- **Memory**: Cross-session context recall > 90%
- **Storage**: Analysis persistence with zero data loss
- **Reasoning**: Multi-step chains with tool coordination
- **Streaming**: Progressive disclosure without corruption
- **Deep Dive**: Basic reasoning exploration functional

### Deferred Complexity
- Multi-user concurrency
- Advanced error recovery
- Production-scale caching
- Complex memory evolution
- FastAPI backend integration

## Resource References

### Essential Documents
1. **PRD.md**: Understand validation requirements
2. **architecture/architecture-poc.md**: Follow streamlined patterns
3. **architecture/coding-standards.md**: Code style and conventions
4. **architecture/tech-stack.md**: Technology choices and rationale

### Development Commands
```bash
# Project setup
poetry install
poetry run streamlit run app.py

# Testing
poetry run pytest tests/

# Code quality (PoC-appropriate)
poetry run black .
poetry run isort .
```

### Key Constraints
- **Timeline**: 2-week PoC delivery
- **Scope**: Agno validation, not production features
- **Quality**: Working code over perfect code
- **Focus**: Demonstrate Memory, Storage, Reasoning, Streaming

## Conclusion

This guide provides the essential patterns and constraints for developing the Market Regime Analysis Agent PoC. Follow the streamlined architecture in architecture-poc.md, adhere to the coding standards, and focus on validating Agno's core capabilities within the 2-week timeline.

Remember: This is a PoC to prove Agno framework capabilities. Prioritize working demonstrations over production polish.