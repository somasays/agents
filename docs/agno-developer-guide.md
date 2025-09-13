# Comprehensive Developer Guide for Agno

## Table of Contents
1. [Framework Overview](#framework-overview)
2. [Installation and Setup](#installation-and-setup)
3. [Core Concepts and Components](#core-concepts-and-components)
4. [Agent Development](#agent-development)
5. [Tools and Integrations](#tools-and-integrations)
6. [Knowledge and RAG](#knowledge-and-rag)
7. [Multi-Agent Systems](#multi-agent-systems)
8. [Workflows and Orchestration](#workflows-and-orchestration)
9. [Memory and Persistence](#memory-and-persistence)
10. [Performance and Optimization](#performance-and-optimization)
11. [Advanced Topics](#advanced-topics)
12. [Practical Examples](#practical-examples)
13. [API Reference](#api-reference)
14. [Troubleshooting and FAQ](#troubleshooting-and-faq)

## 1. Framework Overview

### What is Agno?

Agno is a **lightweight, high-performance Python framework** for building Multi-Agent Systems with memory, knowledge, tools, and reasoning capabilities. Originally known as PhiData, Agno represents a paradigm shift in agentic AI development with its focus on simplicity, performance, and flexibility.

### Core Philosophy

Agno is built on three fundamental principles:

1. **Simplicity**: No graphs, chains, or convoluted patterns — just pure Python
2. **Uncompromising Performance**: Blazing fast agents with minimal memory footprint
3. **Truly Agnostic**: Any model, any provider, any modality

### Key Differentiators

**Performance Superiority**
- **Agent instantiation**: ~3μs (microseconds) on average
- **Memory footprint**: ~6.5KB per agent
- **Comparative advantage**: ~10,000x faster than LangGraph, ~50x less memory usage

**Model Agnosticism**
- Unified interface to **23+ model providers**
- No vendor lock-in
- Native multi-modal support (text, image, audio, video)

**Developer Experience**
- Pure Python implementation
- Code-first approach
- Minimal boilerplate
- Production-ready out of the box

### Architecture and Design Principles

Every Agno agent consists of three core components:

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),           # The brain
    tools=[DuckDuckGoTools()],                # External capabilities
    instructions="You are a helpful assistant" # Behavioral guidance
)
```

### The 5 Levels of Agentic Systems

Agno provides a structured progression for building increasingly sophisticated agent systems:

#### Level 1: Agents with Tools and Instructions
Basic agents with tool access and behavioral instructions for simple task execution.

#### Level 2: Agents with Knowledge and Storage
Integration with vector databases for knowledge retrieval and persistent storage for session management.

#### Level 3: Agents with Memory and Reasoning
Long-term memory capabilities with advanced reasoning through step-by-step analysis.

#### Level 4: Agent Teams that Reason and Collaborate
Multi-agent coordination with specialized agents working toward common goals.

#### Level 5: Agentic Workflows with State and Determinism
Full deterministic, stateful multi-agent programs for production-ready workflows.

## 2. Installation and Setup

### System Requirements

- **Python**: 3.8+ (3.12 recommended)
- **Platform**: macOS, Linux, Windows
- **Dependencies**: pip package manager

### Installation Methods

#### Basic Installation
```bash
pip install -U agno
```

#### With Specific Providers
```bash
# OpenAI support
pip install agno openai

# Multiple providers
pip install agno openai anthropic groq

# With additional tools
pip install agno openai duckduckgo-search yfinance lancedb
```

#### Development Installation
```bash
# Clone repository
git clone https://github.com/agno-agi/agno.git
cd agno

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in development mode
pip install -e .
```

### Environment Configuration

Create a `.env` file in your project root:

```env
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
GROQ_API_KEY=your-groq-key
AGNO_TELEMETRY=false  # Optional: disable telemetry
```

### Initial Project Structure

```
my-agno-project/
├── .env                    # Environment variables
├── .gitignore             # Git ignore file
├── requirements.txt       # Python dependencies
├── agents/               # Agent definitions
│   ├── __init__.py
│   ├── basic_agent.py
│   └── reasoning_agent.py
├── tools/                # Custom tools
│   ├── __init__.py
│   └── custom_tools.py
├── workflows/            # Workflow definitions
│   ├── __init__.py
│   └── main_workflow.py
└── main.py              # Entry point
```

### Quick Start Example

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

# Create your first agent
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    description="You are a helpful assistant!",
    markdown=True
)

# Test the agent
agent.print_response("Hello, how can you help me today?", stream=True)
```

## 3. Core Concepts and Components

### Agents and Configuration

Agents are the fundamental building blocks of Agno. Each agent combines a model, tools, and instructions to create an intelligent system.

#### Basic Agent Structure
```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    description="You are a helpful AI assistant",
    instructions=[
        "Be concise and accurate",
        "Always cite sources when making claims",
        "Use markdown formatting for clarity"
    ],
    markdown=True,
    show_tool_calls=True
)
```

#### Advanced Configuration
```python
from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.tools.yfinance import YFinanceTools
from agno.storage.sqlite import SqliteStorage
from agno.memory.v2.memory import Memory
from agno.memory.v2.db.sqlite import SqliteMemoryDb

agent = Agent(
    name="Financial Analyst",
    model=Claude(id="claude-3-7-sonnet-20250514"),
    tools=[
        YFinanceTools(stock_price=True, analyst_recommendations=True)
    ],
    instructions=[
        "Use tables to display financial data",
        "Always include sources in your response",
        "Reason through your analysis step by step"
    ],
    description="Expert financial analyst with reasoning capabilities",
    # Memory configuration
    memory=Memory(
        model=Claude(id="claude-3-7-sonnet-20250514"),
        db=SqliteMemoryDb(table_name="agent_memories", db_file="tmp/agent.db")
    ),
    # Storage configuration
    storage=SqliteStorage(table_name="agent_sessions", db_file="tmp/agent.db"),
    # Performance settings
    exponential_backoff=True,
    retries=2,
    retry_delay=1,
    # Output settings
    markdown=True,
    show_tool_calls=True,
    debug_mode=True
)
```

### Models and Model Providers

Agno supports **23+ model providers** with a unified interface:

#### Popular Providers
- **OpenAI**: GPT-4, GPT-3.5, GPT-4o
- **Anthropic**: Claude 3.5 Sonnet, Claude 4
- **Google**: Gemini 2.0 Flash, Gemini Pro
- **Groq**: Fast inference for Llama models
- **Ollama**: Local model execution
- **Mistral**: Mistral Large, Small
- **DeepSeek**: Advanced reasoning models

#### Model Configuration Examples

```python
# OpenAI
from agno.models.openai import OpenAIChat
model = OpenAIChat(
    id="gpt-4o",
    temperature=0.7,
    max_tokens=2000
)

# Anthropic
from agno.models.anthropic import Claude
model = Claude(
    id="claude-3-7-sonnet-20250514",
    temperature=0.5,
    max_tokens=4000
)

# Local with Ollama
from agno.models.ollama import Ollama
model = Ollama(
    id="llama3.1",
    host="http://localhost:11434"
)
```

### Tools and Tool Creation

Agno includes **80+ built-in toolkits** with thousands of tools:

```python
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.yfinance import YFinanceTools
from agno.tools.reasoning import ReasoningTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        DuckDuckGoTools(max_results=5),
        YFinanceTools(
            stock_price=True,
            analyst_recommendations=True,
            company_info=True
        ),
        ReasoningTools(add_instructions=True)
    ]
)
```

### Custom Tool Development

```python
from agno.tools import tool

@tool
def calculate_compound_interest(principal: float, rate: float, time: int) -> float:
    """Calculate compound interest"""
    return principal * (1 + rate) ** time

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[calculate_compound_interest]
)
```

### Knowledge Bases and RAG

Agno implements "Agentic RAG" - agents dynamically search knowledge bases at runtime:

```python
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase
from agno.vectordb.lancedb import LanceDb
from agno.embedder.openai import OpenAIEmbedder

knowledge_base = PDFUrlKnowledgeBase(
    urls=["https://example.com/document.pdf"],
    vector_db=LanceDb(
        uri="tmp/knowledge_db",
        table_name="documents",
        embedder=OpenAIEmbedder(id="text-embedding-3-small")
    )
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge_base,
    search_knowledge=True  # Adds search_knowledge_base() tool
)

# Load knowledge base
if agent.knowledge:
    agent.knowledge.load()
```

### Memory Systems

Agno provides three types of memory:

1. **Session Storage**: Chat history and session state
2. **User Memories**: Long-term personalized preferences
3. **Session Summaries**: Condensed conversation representations

```python
from agno.memory.v2.memory import Memory
from agno.memory.v2.db.sqlite import SqliteMemoryDb

memory = Memory(
    db=SqliteMemoryDb(
        table_name="user_memories",
        db_file="tmp/memory.db"
    ),
    delete_memories=True,
    clear_memories=True
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    memory=memory,
    user_id="user_123",
    enable_user_memories=True
)
```

## 4. Agent Development

### Creating Basic Agents

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat

# Simple conversational agent
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    description="You are a helpful AI assistant",
    markdown=True
)

# Get response
response = agent.run("What is machine learning?")
print(response.content)

# Stream response
agent.print_response("Explain quantum computing", stream=True)
```

### Agent Configuration Options

```python
agent = Agent(
    # Model configuration
    model=OpenAIChat(id="gpt-4o", temperature=0.7),
    
    # Agent properties
    name="Research Assistant",
    role="Help with research and analysis",
    description="Expert research assistant",
    
    # Instructions
    instructions=[
        "Always search for current information",
        "Provide sources for all claims",
        "Use clear, concise language"
    ],
    
    # Tools
    tools=[DuckDuckGoTools()],
    
    # Memory and storage
    memory=memory_instance,
    storage=storage_instance,
    
    # Session configuration
    session_id="fixed_session_id",
    user_id="user_123",
    
    # Performance
    exponential_backoff=True,
    retries=3,
    retry_delay=2,
    
    # Output formatting
    markdown=True,
    show_tool_calls=True,
    debug_mode=False
)
```

### Instructions and Prompting Strategies

```python
from datetime import datetime

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    instructions=f"""
    You are a financial analyst.
    Current date: {datetime.now().strftime('%Y-%m-%d')}
    
    Guidelines:
    - Use tables for financial data
    - Include ticker symbols
    - Provide risk assessments
    - Consider market conditions
    - Be objective and data-driven
    """,
    add_datetime_to_instructions=True,
    tools=[YFinanceTools()]
)
```

### Multi-modal Capabilities

#### Image Understanding
```python
from agno.media import Image
import requests

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    markdown=True
)

# Process image
response = requests.get("https://example.com/image.jpg")
image = Image(content=response.content)

agent.print_response(
    "Describe this image in detail",
    images=[image]
)
```

#### Audio Processing
```python
from agno.media import Audio

agent = Agent(
    model=OpenAIChat(
        id="gpt-4o-audio-preview",
        modalities=["text", "audio"],
        audio={"voice": "alloy", "format": "wav"}
    )
)

# Process audio
audio = Audio(content=audio_bytes, format="wav")
agent.print_response("What's in this audio?", audio=[audio])
```

### Agent Lifecycle Management

```python
from agno.storage.agent.sqlite import SqliteAgentStorage

# Configure persistent storage
storage = SqliteAgentStorage(
    table_name="agent_sessions",
    db_file="tmp/agent_storage.db"
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    storage=storage,
    session_id="user_123"  # Fixed session ID for persistence
)

# Agent automatically saves and restores state
response = agent.run("What did we discuss last time?")

# Access session state
current_state = agent.session_state
agent.session_state["user_preferences"] = {"theme": "dark"}
```

## 5. Tools and Integrations

### Built-in Tool Ecosystem

Agno provides **80+ toolkits** containing thousands of tools organized by category:

#### Tool Categories

**Search & Web**
```python
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.google import GoogleSearch
from agno.tools.wikipedia import WikipediaTools
from agno.tools.arxiv import ArxivTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        DuckDuckGoTools(max_results=5),
        WikipediaTools(),
        ArxivTools()
    ]
)
```

**Data & Finance**
```python
from agno.tools.yfinance import YFinanceTools
from agno.tools.csv import CSVTools
from agno.tools.pandas import PandasTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        YFinanceTools(
            stock_price=True,
            analyst_recommendations=True,
            company_info=True,
            company_news=True
        ),
        CSVTools(),
        PandasTools()
    ]
)
```

**Communication**
```python
from agno.tools.email import EmailTools
from agno.tools.slack import SlackTools
from agno.tools.discord import DiscordTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        EmailTools(),
        SlackTools(),
        DiscordTools()
    ]
)
```

### Custom Tool Development

#### Function-based Tools
```python
from agno.tools import tool

@tool
def get_weather(city: str) -> str:
    """Get weather information for a city"""
    # Implementation here
    return f"Weather in {city}: 72°F, sunny"

@tool(show_result=True)
def calculate_roi(investment: float, returns: float) -> float:
    """Calculate return on investment"""
    roi = ((returns - investment) / investment) * 100
    return f"ROI: {roi:.2f}%"

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[get_weather, calculate_roi]
)
```

#### Toolkit Classes
```python
from agno.tools import Toolkit

class DataAnalysisToolkit(Toolkit):
    def __init__(self):
        super().__init__(name="data_analysis")
        self.register(self.analyze_csv)
        self.register(self.generate_report)
    
    def analyze_csv(self, file_path: str) -> dict:
        """Analyze CSV file and return statistics"""
        # Implementation
        return {"rows": 100, "columns": 5}
    
    def generate_report(self, data: dict) -> str:
        """Generate analysis report"""
        return f"Analysis complete: {data}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DataAnalysisToolkit()]
)
```

### Integration with External APIs

```python
import requests
from agno.tools import tool

@tool
def call_external_api(endpoint: str, params: dict) -> dict:
    """Call external API with parameters"""
    response = requests.get(f"https://api.example.com/{endpoint}", params=params)
    return response.json()

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[call_external_api],
    instructions="Use the external API to gather information"
)
```

## 6. Knowledge and RAG

### Knowledge Base Types

Agno supports multiple knowledge base types:

```python
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.knowledge.website import WebsiteKnowledgeBase
from agno.knowledge.text import TextKnowledgeBase
from agno.knowledge.csv import CSVKnowledgeBase
from agno.knowledge.combined import CombinedKnowledgeBase
```

### Vector Database Integrations

Agno supports **20+ vector databases**:

```python
# LanceDB (Local)
from agno.vectordb.lancedb import LanceDb
vector_db = LanceDb(
    uri="tmp/lancedb",
    table_name="documents",
    search_type=SearchType.hybrid
)

# PgVector (PostgreSQL)
from agno.vectordb.pgvector import PgVector
vector_db = PgVector(
    table_name="documents",
    db_url="postgresql+psycopg://user:pass@localhost:5432/ai",
    search_type=SearchType.hybrid
)

# Pinecone (Cloud)
from agno.vectordb.pinecone import PineconeDB
vector_db = PineconeDB(
    index_name="documents",
    api_key="your-api-key"
)
```

### Implementing RAG

```python
from agno.agent import Agent
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase
from agno.vectordb.pgvector import PgVector, SearchType
from agno.embedder.openai import OpenAIEmbedder

# Create vector database
vector_db = PgVector(
    table_name="documents",
    db_url="postgresql+psycopg://ai:ai@localhost:5532/ai",
    search_type=SearchType.hybrid,
    embedder=OpenAIEmbedder(id="text-embedding-3-small")
)

# Create knowledge base
knowledge_base = PDFUrlKnowledgeBase(
    urls=[
        "https://example.com/doc1.pdf",
        "https://example.com/doc2.pdf"
    ],
    vector_db=vector_db,
    chunk_size=1000,
    chunk_overlap=200
)

# Create agent with RAG
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    knowledge=knowledge_base,
    search_knowledge=True,  # Agentic RAG
    add_references=False,   # Don't always inject context
    read_chat_history=True
)

# Load knowledge base
knowledge_base.load(upsert=True)

# Query with RAG
agent.print_response("What are the key points in the documents?")
```

### Document Processing and Chunking

```python
# Async loading for large datasets
await knowledge_base.aload(recreate=False)

# Custom chunking strategy
knowledge_base = PDFUrlKnowledgeBase(
    urls=urls,
    vector_db=vector_db,
    chunk_size=500,      # Smaller chunks for detailed retrieval
    chunk_overlap=100,   # Overlap for context preservation
)
```

## 7. Multi-Agent Systems

### Agent Teams and Collaboration

Agno supports three team coordination modes:

```python
from agno.agent import Agent
from agno.team import Team
from agno.models.openai import OpenAIChat

# Create specialized agents
researcher = Agent(
    name="Researcher",
    role="Research and gather information",
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    instructions="Always cite sources"
)

analyst = Agent(
    name="Analyst",
    role="Analyze data and provide insights",
    model=OpenAIChat(id="gpt-4o"),
    tools=[YFinanceTools()],
    instructions="Use data visualization"
)

writer = Agent(
    name="Writer",
    role="Create comprehensive reports",
    model=OpenAIChat(id="gpt-4o"),
    instructions="Write in clear, professional style"
)

# Create team with coordination mode
team = Team(
    name="Research Team",
    mode="coordinate",  # or "route", "collaborate"
    members=[researcher, analyst, writer],
    model=OpenAIChat(id="gpt-4o"),
    instructions="Provide comprehensive analysis",
    enable_agentic_context=True,
    show_members_responses=True
)

# Execute team task
team.print_response("Analyze the AI industry trends for 2025")
```

### Communication Patterns

```python
# Shared memory for team coordination
from agno.memory.v2.memory import Memory
from agno.memory.v2.db.sqlite import SqliteMemoryDb

team_memory = Memory(
    db=SqliteMemoryDb(table_name="team_memory")
)

# Create agents with shared memory
agent1 = Agent(
    name="Agent 1",
    model=OpenAIChat(id="gpt-4o"),
    memory=team_memory
)

agent2 = Agent(
    name="Agent 2",
    model=OpenAIChat(id="gpt-4o"),
    memory=team_memory
)

team = Team(
    members=[agent1, agent2],
    memory=team_memory,
    enable_user_memories=True
)
```

### Team Hierarchies and Roles

```python
# Multi-level team structure
research_team = Team(
    name="Research Sub-team",
    members=[web_researcher, academic_researcher],
    mode="collaborate"
)

analysis_team = Team(
    name="Analysis Sub-team",
    members=[data_analyst, financial_analyst],
    mode="collaborate"
)

master_team = Team(
    name="Master Team",
    members=[research_team, analysis_team, report_writer],
    mode="coordinate",
    instructions="Coordinate between sub-teams for comprehensive analysis"
)
```

## 8. Workflows and Orchestration

### Agentic Workflows

Workflows are **deterministic, stateful multi-agent programs** built with pure Python:

```python
from typing import Iterator
from agno.agent import Agent, RunResponse
from agno.workflow import Workflow
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

class ResearchWorkflow(Workflow):
    """Multi-stage research workflow"""
    
    # Define agents
    searcher: Agent = Agent(
        model=OpenAIChat(id="gpt-4o-mini"),
        tools=[DuckDuckGoTools()],
        description="Research specialist"
    )
    
    analyzer: Agent = Agent(
        model=OpenAIChat(id="gpt-4o"),
        description="Data analyst"
    )
    
    writer: Agent = Agent(
        model=OpenAIChat(id="gpt-4o"),
        description="Report writer",
        markdown=True
    )
    
    def run(self, topic: str, use_cache: bool = True) -> Iterator[RunResponse]:
        # Check cache
        if use_cache and self.get_cached_result(topic):
            yield RunResponse(content=self.get_cached_result(topic))
            return
        
        # Research phase
        research_results = self.searcher.run(f"Research: {topic}")
        
        # Analysis phase
        analysis = self.analyzer.run(
            f"Analyze this data: {research_results.content}"
        )
        
        # Writing phase
        yield from self.writer.run(
            f"Write a report based on: {analysis.content}",
            stream=True
        )
        
        # Cache results
        self.cache_result(topic, self.writer.run_response.content)

# Use workflow
workflow = ResearchWorkflow()
workflow.print_response("AI trends in healthcare")
```

### State Management

```python
class StatefulWorkflow(Workflow):
    """Workflow with persistent state"""
    
    def __init__(self):
        super().__init__()
        self.session_state["step"] = 0
        self.session_state["results"] = []
    
    def run(self, task: str) -> Iterator[RunResponse]:
        # Access and update state
        current_step = self.session_state["step"]
        
        if current_step == 0:
            # First step
            result = self.agent1.run(task)
            self.session_state["results"].append(result.content)
            self.session_state["step"] = 1
            
        elif current_step == 1:
            # Second step using previous results
            previous = self.session_state["results"]
            result = self.agent2.run(f"Continue from: {previous}")
            self.session_state["step"] = 2
            
        yield result
```

### Error Handling and Recovery

```python
class RobustWorkflow(Workflow):
    """Workflow with error handling"""
    
    def run(self, task: str) -> Iterator[RunResponse]:
        try:
            # Primary execution path
            result = self.primary_agent.run(task)
            
            if not result.content:
                raise ValueError("No content generated")
                
            yield result
            
        except Exception as e:
            # Fallback path
            self.log_error(f"Primary failed: {e}")
            
            # Try alternative approach
            fallback_result = self.fallback_agent.run(
                f"Alternative approach for: {task}"
            )
            
            yield fallback_result
        
        finally:
            # Cleanup
            self.cleanup_resources()
```

## 9. Memory and Persistence

### Session Memory Implementation

```python
from agno.storage.sqlite import SqliteStorage
from agno.storage.postgres import PostgresStorage

# SQLite for development
dev_storage = SqliteStorage(
    table_name="agent_sessions",
    db_file="tmp/agent.db"
)

# PostgreSQL for production
prod_storage = PostgresStorage(
    table_name="agent_sessions",
    db_url="postgresql+psycopg://user:pass@localhost:5432/ai"
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    storage=prod_storage,
    session_id="user_session_123",
    add_history_to_messages=True,
    num_history_runs=5  # Keep last 5 interactions
)
```

### Long-term Memory Strategies

```python
from agno.memory.v2.memory import Memory
from agno.memory.v2.db.postgres import PostgresMemoryDb

# Configure long-term memory
memory = Memory(
    db=PostgresMemoryDb(
        table_name="user_memories",
        db_url="postgresql://localhost:5432/ai"
    ),
    model=OpenAIChat(id="gpt-4o"),  # Model for memory operations
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    memory=memory,
    user_id="user_123",
    enable_user_memories=True,
    enable_agentic_memory=True,  # Agent can manage its own memory
    enable_session_summaries=True
)

# Memory operations
agent.memory.add_memory("User prefers detailed technical explanations")
memories = agent.memory.get_memories(user_id="user_123")
```

### Data Persistence Options

```python
# Redis for high-performance caching
from agno.storage.redis import RedisStorage
redis_storage = RedisStorage(
    host="localhost",
    port=6379,
    db=0
)

# MongoDB for document storage
from agno.storage.mongodb import MongoDBStorage
mongo_storage = MongoDBStorage(
    connection_string="mongodb://localhost:27017/",
    database="agno",
    collection="sessions"
)

# Google Cloud Storage
from agno.storage.gcs import GCSStorage
gcs_storage = GCSStorage(
    bucket="my-agent-storage",
    credentials_path="path/to/credentials.json"
)
```

### Memory Optimization Techniques

```python
# Optimize chat history
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    storage=storage,
    # Memory optimization settings
    add_history_to_messages=True,
    num_history_runs=3,           # Only keep recent 3 exchanges
    read_chat_history=True,       # Tool for accessing full history
    enable_session_summaries=True, # Summarize long conversations
    
    # Smart memory management
    memory_cleanup_threshold=100,  # Cleanup after 100 messages
    compress_old_memories=True
)

# Manual memory management
agent.clear_memory()  # Clear all memories
agent.compress_session_history()  # Compress old messages
```

## 10. Performance and Optimization

### Performance Characteristics

**Core Metrics:**
- **Agent instantiation**: ~3μs (10,000x faster than LangGraph)
- **Memory usage**: ~6.5KB per agent (50x less than LangGraph)
- **Tool execution**: Parallel by default
- **Response latency**: Model-dependent, framework adds minimal overhead

### Optimization Strategies

#### Agent Optimization
```python
# Use appropriate models for tasks
simple_agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),  # Faster for simple tasks
    tools=[],  # Minimize tools for speed
)

complex_agent = Agent(
    model=Claude(id="claude-3-7-sonnet-20250514"),  # Better for complex reasoning
    tools=[DuckDuckGoTools(), YFinanceTools()],
    reasoning_model=Groq(id="deepseek-r1-distill-llama-70b")  # Separate reasoning
)
```

#### Caching Implementation
```python
from functools import lru_cache

@lru_cache(maxsize=100)
@tool
def expensive_calculation(param: str) -> str:
    """Cached expensive operation"""
    # Complex calculation
    return result

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[expensive_calculation],
    storage=SqliteStorage(  # Enable response caching
        table_name="agent_cache",
        enable_caching=True
    )
)
```

#### Async Operations
```python
# Async agent operations
async def process_multiple_queries(queries: list):
    agent = Agent(model=OpenAIChat(id="gpt-4o"))
    
    # Process queries concurrently
    tasks = [agent.arun(query) for query in queries]
    results = await asyncio.gather(*tasks)
    
    return results

# Async knowledge loading
await knowledge_base.aload(recreate=False)
```

### Monitoring and Debugging

```python
import time
from agno.monitoring import AgentMonitor

# Enable monitoring
monitor = AgentMonitor(
    agent_id="production_agent",
    metrics_endpoint="https://metrics.example.com"
)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    monitoring=monitor,
    debug_mode=True,          # Detailed logs
    show_tool_calls=True,     # Display tool usage
    track_token_usage=True    # Token counting
)

# Performance tracking
start_time = time.time()
response = agent.run("Complex query")
execution_time = time.time() - start_time

print(f"Execution time: {execution_time:.2f}s")
print(f"Tokens used: {response.metrics.get('total_tokens', 0)}")
```

### Scaling Considerations

```python
# Production configuration
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.storage.postgres import PostgresStorage
from agno.monitoring import ProductionMonitor

class ScalableAgentFactory:
    def __init__(self, db_url: str, monitoring_url: str):
        self.storage = PostgresStorage(
            db_url=db_url,
            pool_size=20,  # Connection pooling
            max_overflow=10
        )
        self.monitor = ProductionMonitor(monitoring_url)
    
    def create_agent(self, session_id: str) -> Agent:
        return Agent(
            model=OpenAIChat(
                id="gpt-4o",
                timeout=30,  # Request timeout
                max_retries=3
            ),
            storage=self.storage,
            monitoring=self.monitor,
            session_id=session_id,
            # Performance settings
            parallel_tool_calls=True,
            max_concurrent_tools=5,
            response_timeout=60
        )
```

## 11. Advanced Topics

### Custom Model Integrations

```python
from agno.models.openai.like import OpenAILike

# Custom OpenAI-compatible endpoint
custom_model = OpenAILike(
    id="custom-model-v1",
    api_key="your-api-key",
    base_url="https://api.custom-provider.com/v1"
)

# Using multiple providers
from agno.models.anthropic import Claude
from agno.models.groq import Groq

# Hybrid reasoning approach
agent = Agent(
    model=Claude(id="claude-3-7-sonnet-20250514"),      # Main model
    reasoning_model=Groq(id="deepseek-r1-distill-llama-70b"),  # Reasoning
    fallback_model=OpenAIChat(id="gpt-4o-mini")         # Fallback
)
```

### Advanced Reasoning Patterns

```python
from agno.tools.reasoning import ReasoningTools

# Multi-step reasoning agent
reasoning_agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        ReasoningTools(add_instructions=True),
        DuckDuckGoTools(),
        YFinanceTools()
    ],
    instructions=[
        "Break down complex problems into steps",
        "Validate each reasoning step",
        "Use tools to verify assumptions",
        "Provide confidence scores for conclusions"
    ],
    reasoning=True
)

# Chain-of-thought implementation
cot_agent = Agent(
    model=Claude(id="claude-3-7-sonnet-20250514"),
    instructions="""
    Use chain-of-thought reasoning:
    1. State the problem clearly
    2. List known facts
    3. Identify what needs to be determined
    4. Work through the solution step-by-step
    5. Verify the answer
    """
)
```

### Security Considerations

```python
from agno.security import SecurityConfig, InputValidator

# Security configuration
security = SecurityConfig(
    validate_inputs=True,
    sanitize_outputs=True,
    max_input_length=10000,
    allowed_tools=["DuckDuckGoTools", "YFinanceTools"],
    blocked_patterns=["password", "api_key", "secret"]
)

# Input validation
validator = InputValidator(
    max_length=5000,
    allowed_chars=r"[a-zA-Z0-9\s\.\,\!\?]",
    block_patterns=["<script>", "DROP TABLE"]
)

secure_agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    security=security,
    input_validator=validator,
    tools=[DuckDuckGoTools()],  # Only allowed tools
)
```

### Production Deployment

```python
# Dockerfile for production
"""
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

# FastAPI integration
from fastapi import FastAPI, HTTPException
from agno.agent import Agent

app = FastAPI()

@app.post("/agent/chat")
async def chat(message: str, session_id: str):
    try:
        agent = Agent(
            model=OpenAIChat(id="gpt-4o"),
            session_id=session_id
        )
        response = await agent.arun(message)
        return {"response": response.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Health check
@app.get("/health")
async def health():
    return {"status": "healthy"}
```

### Monitoring and Observability

```python
# Comprehensive monitoring setup
from agno.monitoring import MetricsCollector, TracingConfig
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Metrics collection
metrics = MetricsCollector(
    service_name="agno-production",
    metrics_port=9090,
    export_interval=60
)

# Tracing configuration
tracing = TracingConfig(
    service_name="agno-agents",
    jaeger_endpoint="http://localhost:14268/api/traces",
    sample_rate=0.1
)

# Production agent with full observability
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    monitoring=metrics,
    tracing=tracing,
    # Logging callbacks
    on_start=lambda: logger.info("Agent started"),
    on_complete=lambda r: logger.info(f"Agent completed: {r.metrics}"),
    on_error=lambda e: logger.error(f"Agent error: {e}")
)
```

## 12. Practical Examples

### Step-by-Step Tutorials

#### Tutorial 1: Basic Conversational Agent
```python
# 01_basic_agent.py
from agno.agent import Agent
from agno.models.openai import OpenAIChat

# Create a simple agent
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    description="You are a friendly AI assistant",
    instructions=[
        "Be helpful and concise",
        "Use a friendly tone",
        "Ask clarifying questions when needed"
    ],
    markdown=True
)

# Interactive conversation
print("Chat with the agent (type 'exit' to quit)")
while True:
    user_input = input("\nYou: ")
    if user_input.lower() == 'exit':
        break
    
    print("\nAgent: ", end="")
    agent.print_response(user_input, stream=True)
```

#### Tutorial 2: Research Assistant
```python
# 02_research_assistant.py
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.arxiv import ArxivTools

# Create research assistant
research_agent = Agent(
    name="Research Assistant",
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        DuckDuckGoTools(max_results=5),
        ArxivTools()
    ],
    instructions=[
        "Search for current information",
        "Cite all sources",
        "Provide balanced perspectives",
        "Summarize key findings"
    ],
    show_tool_calls=True,
    markdown=True
)

# Research a topic
topic = "Latest advances in quantum computing"
print(f"Researching: {topic}\n")
research_agent.print_response(
    f"Research and provide a comprehensive summary of: {topic}",
    stream=True
)
```

#### Tutorial 3: Financial Analysis Agent
```python
# 03_financial_analyst.py
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.yfinance import YFinanceTools
from agno.tools.reasoning import ReasoningTools

# Create financial analyst
analyst = Agent(
    name="Financial Analyst",
    model=OpenAIChat(id="gpt-4o"),
    tools=[
        YFinanceTools(
            stock_price=True,
            analyst_recommendations=True,
            company_info=True,
            income_statements=True,
            balance_sheets=True
        ),
        ReasoningTools(add_instructions=True)
    ],
    instructions=[
        "Use tables for financial data",
        "Provide clear buy/hold/sell recommendations",
        "Include risk analysis",
        "Reason through your analysis step by step"
    ],
    markdown=True,
    show_tool_calls=True
)

# Analyze a stock
stock = "AAPL"
analyst.print_response(
    f"Provide a comprehensive analysis of {stock} including current price, "
    f"financials, analyst recommendations, and your own recommendation with reasoning",
    stream=True
)
```

### Real-World Use Cases

#### Customer Support System
```python
from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.knowledge.text import TextKnowledgeBase
from agno.memory.v2.memory import Memory

# Create support agent with knowledge and memory
support_agent = Agent(
    name="Customer Support",
    model=Claude(id="claude-3-7-sonnet-20250514"),
    knowledge=TextKnowledgeBase(
        path="support_docs/",
        vector_db=vector_db
    ),
    memory=Memory(db=memory_db),
    instructions=[
        "Be empathetic and helpful",
        "Search knowledge base for solutions",
        "Remember customer preferences",
        "Escalate complex issues"
    ],
    enable_user_memories=True,
    search_knowledge=True
)

# Handle support query
support_agent.print_response(
    "I'm having trouble logging into my account",
    user_id="customer_123"
)
```

#### Content Generation Workflow
```python
class BlogPostWorkflow(Workflow):
    """Automated blog post generation"""
    
    researcher: Agent = Agent(
        model=OpenAIChat(id="gpt-4o"),
        tools=[DuckDuckGoTools(), ArxivTools()],
        description="Research expert"
    )
    
    writer: Agent = Agent(
        model=Claude(id="claude-3-7-sonnet-20250514"),
        description="Professional writer",
        instructions=[
            "Write engaging content",
            "Use clear structure with headers",
            "Include relevant examples",
            "Optimize for SEO"
        ]
    )
    
    editor: Agent = Agent(
        model=OpenAIChat(id="gpt-4o"),
        description="Copy editor",
        instructions=[
            "Check grammar and style",
            "Ensure factual accuracy",
            "Improve readability"
        ]
    )
    
    def run(self, topic: str, keywords: list) -> Iterator[RunResponse]:
        # Research phase
        research = self.researcher.run(
            f"Research {topic} focusing on: {', '.join(keywords)}"
        )
        
        # Writing phase
        draft = self.writer.run(
            f"Write a 1000-word blog post about {topic} "
            f"based on this research: {research.content}"
        )
        
        # Editing phase
        yield from self.editor.run(
            f"Edit and improve this blog post: {draft.content}",
            stream=True
        )

# Generate blog post
workflow = BlogPostWorkflow()
workflow.print_response(
    topic="The Future of AI in Healthcare",
    keywords=["AI diagnosis", "personalized medicine", "healthcare automation"]
)
```

## 13. API Reference

### Agent Class

```python
class Agent:
    """Main agent class for Agno framework"""
    
    def __init__(
        self,
        # Model configuration
        model: Model,                          # Required: LLM model
        reasoning_model: Optional[Model] = None,
        fallback_model: Optional[Model] = None,
        
        # Agent identity
        name: Optional[str] = None,
        role: Optional[str] = None,
        description: Optional[str] = None,
        
        # Instructions and behavior
        instructions: Union[str, List[str]] = None,
        add_datetime_to_instructions: bool = False,
        
        # Tools and capabilities
        tools: Optional[List[Union[Callable, Toolkit]]] = None,
        show_tool_calls: bool = False,
        tool_call_limit: Optional[int] = None,
        tool_choice: Optional[str] = None,
        
        # Knowledge and RAG
        knowledge: Optional[KnowledgeBase] = None,
        search_knowledge: bool = True,
        add_references: bool = False,
        
        # Memory configuration
        memory: Optional[Memory] = None,
        enable_user_memories: bool = False,
        enable_session_summaries: bool = False,
        
        # Storage configuration
        storage: Optional[Storage] = None,
        session_id: Optional[str] = None,
        user_id: Optional[str] = None,
        
        # History management
        add_history_to_messages: bool = False,
        num_history_runs: int = 5,
        read_chat_history: bool = False,
        
        # Performance settings
        exponential_backoff: bool = True,
        retries: int = 3,
        retry_delay: float = 1.0,
        
        # Output configuration
        markdown: bool = False,
        response_model: Optional[BaseModel] = None,
        structured_outputs: bool = False,
        
        # Monitoring and debugging
        debug_mode: bool = False,
        monitoring: bool = True,
        telemetry: bool = True
    ):
        """Initialize an Agno agent"""
```

### Key Methods

```python
# Synchronous methods
agent.run(message: str, images: List = None, **kwargs) -> RunResponse
agent.print_response(message: str, stream: bool = True) -> None
agent.get_response(message: str) -> RunResponse

# Asynchronous methods
await agent.arun(message: str, **kwargs) -> RunResponse
await agent.aprint_response(message: str, stream: bool = True) -> None

# Memory and state methods
agent.clear_memory() -> None
agent.get_session_state() -> Dict
agent.update_session_state(state: Dict) -> None

# Tool management
agent.add_tool(tool: Callable) -> None
agent.remove_tool(tool_name: str) -> None
agent.get_tools() -> List[Dict]
```

### Model Providers

```python
# OpenAI
from agno.models.openai import OpenAIChat
model = OpenAIChat(
    id: str = "gpt-4o",
    api_key: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    top_p: float = 1.0,
    frequency_penalty: float = 0.0,
    presence_penalty: float = 0.0,
    response_format: Optional[Dict] = None
)

# Anthropic
from agno.models.anthropic import Claude
model = Claude(
    id: str = "claude-3-7-sonnet-20250514",
    api_key: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 4096
)

# Google Gemini
from agno.models.google import Gemini
model = Gemini(
    id: str = "gemini-2.0-flash-exp",
    api_key: Optional[str] = None,
    temperature: float = 0.7,
    max_output_tokens: Optional[int] = None
)
```

### Storage Options

```python
# SQLite Storage
from agno.storage.sqlite import SqliteStorage
storage = SqliteStorage(
    table_name: str = "agent_sessions",
    db_file: str = "agent.db",
    auto_save: bool = True
)

# PostgreSQL Storage
from agno.storage.postgres import PostgresStorage
storage = PostgresStorage(
    table_name: str = "agent_sessions",
    db_url: str = "postgresql://user:pass@localhost:5432/db",
    pool_size: int = 10,
    schema: Optional[str] = None
)

# MongoDB Storage
from agno.storage.mongodb import MongoDBStorage
storage = MongoDBStorage(
    connection_string: str,
    database: str,
    collection: str
)
```

## 14. Troubleshooting and FAQ

### Common Issues and Solutions

#### Issue: Model Not Responding
```python
# Problem: Agent not generating responses
# Solution: Check API key and model configuration

import os

# Verify API key is set
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not set")

# Test with explicit configuration
agent = Agent(
    model=OpenAIChat(
        id="gpt-4o",
        api_key=os.getenv("OPENAI_API_KEY"),
        timeout=30  # Add timeout
    ),
    debug_mode=True  # Enable debug logs
)
```

#### Issue: Tool Calls Failing
```python
# Problem: Tools not executing properly
# Solution: Validate tool configuration and error handling

from agno.tools import tool

@tool
def safe_tool(param: str) -> str:
    """Tool with error handling"""
    try:
        # Tool logic here
        return f"Result: {param}"
    except Exception as e:
        return f"Tool error: {str(e)}"

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[safe_tool],
    show_tool_calls=True,  # Debug tool calls
    debug_mode=True
)
```

#### Issue: Memory Not Persisting
```python
# Problem: Agent not remembering previous conversations
# Solution: Configure storage and session properly

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    storage=SqliteStorage(
        table_name="sessions",
        db_file="persistent.db"
    ),
    session_id="user_123",  # Fixed session ID
    add_history_to_messages=True,
    num_history_runs=5
)

# Verify storage is working
print(f"Session ID: {agent.session_id}")
print(f"Storage configured: {agent.storage is not None}")
```

### Performance Optimization Tips

```python
# 1. Use appropriate model sizes
light_agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),  # Faster, cheaper
    tools=[]  # Minimal tools
)

heavy_agent = Agent(
    model=Claude(id="claude-3-7-sonnet-20250514"),  # Better reasoning
    tools=[DuckDuckGoTools(), YFinanceTools()]
)

# 2. Implement caching
from functools import lru_cache

@lru_cache(maxsize=100)
@tool
def cached_search(query: str) -> str:
    """Cached search results"""
    return perform_search(query)

# 3. Use async operations for parallel processing
async def process_batch(queries: List[str]):
    agent = Agent(model=OpenAIChat(id="gpt-4o"))
    tasks = [agent.arun(q) for q in queries]
    return await asyncio.gather(*tasks)
```

### Debugging Techniques

```python
# Enable comprehensive debugging
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    debug_mode=True,
    show_tool_calls=True,
    monitoring=True,
    # Custom logging
    on_start=lambda: print("Starting agent..."),
    on_complete=lambda r: print(f"Completed: {r.metrics}"),
    on_error=lambda e: print(f"Error: {e}")
)

# Use environment variables for debugging
os.environ["AGNO_DEBUG"] = "true"
os.environ["AGNO_LOG_LEVEL"] = "DEBUG"
```

### FAQ

**Q: How do I reduce token usage?**
```python
# Use concise instructions and limit history
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    instructions="Be concise",  # Short instructions
    num_history_runs=3,         # Limit context
    max_tokens=500              # Limit response length
)
```

**Q: Can I use local models?**
```python
# Yes, use Ollama for local models
from agno.models.ollama import Ollama

local_agent = Agent(
    model=Ollama(
        id="llama3.1",
        host="http://localhost:11434"
    )
)
```

**Q: How do I handle rate limits?**
```python
# Configure retry and backoff settings
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    exponential_backoff=True,
    retries=5,
    retry_delay=2.0,
    # Add rate limiting
    rate_limit=10,  # Requests per minute
    rate_limit_window=60
)
```

### Community Resources

- **Documentation**: https://docs.agno.com
- **GitHub**: https://github.com/agno-agi/agno
- **Discord**: https://discord.gg/4MtYHHrgA8
- **Examples**: https://github.com/agno-agi/agno/tree/main/cookbook

### Migration Guide

If migrating from PhiData to Agno:

```python
# Old PhiData code
from phi.agent import Agent  # Old import

# New Agno code
from agno.agent import Agent  # New import

# API remains largely the same
agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DuckDuckGoTools()],
    instructions="You are a helpful assistant"
)
```

---

## Conclusion

Agno represents a significant advancement in the development of agentic AI systems. With its exceptional performance characteristics, comprehensive feature set, and developer-friendly design, it provides everything needed to build sophisticated multi-agent applications from simple chatbots to complex enterprise systems.

The framework's key strengths include:
- **Blazing fast performance** with 3μs agent instantiation
- **Minimal memory footprint** of just 6.5KB per agent  
- **Support for 23+ model providers** with no vendor lock-in
- **80+ built-in toolkits** with thousands of ready-to-use tools
- **Native multi-modal capabilities** for text, image, audio, and video
- **Advanced memory and reasoning** capabilities
- **Production-ready features** including monitoring, deployment, and scaling

Whether you're building a simple conversational agent or a complex multi-agent system, Agno provides the tools, performance, and flexibility to bring your vision to life.