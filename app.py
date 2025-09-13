"""
Market Regime Analysis PoC - Main Streamlit Application

This is the main entry point for the PoC application demonstrating
Agno framework capabilities for Memory, Storage, Reasoning, and Streaming.
"""

import streamlit as st
import logging
from datetime import datetime
from typing import Optional
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import configuration
try:
    from config.settings import settings
    from config.database import db_manager
except ImportError as e:
    st.error(f"Configuration import error: {e}")
    st.stop()

# Import agent components
try:
    from agents.market_regime_agent import MarketRegimeAgent
    from utils.streamlit_helpers import StreamlitAgentInterface
except ImportError as e:
    # For testing - these components are being developed
    MarketRegimeAgent = None
    StreamlitAgentInterface = None

class MarketRegimeApp:
    """Main Streamlit application class for Market Regime Analysis"""
    
    def __init__(self):
        """Initialize the MarketRegimeApp with agent connection"""
        self.agent = None
        self.interface = None
        
        # Initialize agent if components are available
        if MarketRegimeAgent and StreamlitAgentInterface:
            try:
                self.agent = MarketRegimeAgent()
                self.interface = StreamlitAgentInterface(self.agent)
            except Exception as e:
                logger.warning(f"Agent initialization failed: {e}")
    
    def render_header(self):
        """Render application header"""
        st.title("📈 Market Regime Analysis Agent")
        st.subheader("Agno Framework PoC - Memory, Storage, Reasoning & Streaming Validation")
    
    def render_sidebar(self):
        """Render sidebar with tool information and status"""
        st.sidebar.header("PoC Status")
        
        # Agent status
        if self.agent:
            st.sidebar.success("✅ Agent Ready")
            st.sidebar.info(f"Tools: {len(self.agent.tools)} available")
        else:
            st.sidebar.warning("⏳ Agent Initializing")
    
    def render_chat_interface(self):
        """Render main chat interface for agent interaction"""
        st.header("🤖 Agent Interaction")
        
        if not self.interface:
            st.warning("Agent interface not ready yet")
            return
        
        # Chat input
        if query := st.chat_input("Ask about market regime analysis..."):
            with st.chat_message("user"):
                st.write(query)
            
            # Process query
            with st.chat_message("assistant"):
                try:
                    response = self.interface.process_query_sync(query)
                    st.write(response)
                except Exception as e:
                    st.error(f"Error processing query: {e}")


def initialize_app() -> bool:
    """Initialize the application with basic checks"""
    try:
        # Test database connection
        if not db_manager.test_connection():
            st.error("❌ Database connection failed. Please check PostgreSQL is running.")
            return False
        
        st.success("✅ Database connection successful")
        
        # Validate settings (skip API key validation for now)
        st.info("⚙️ Application settings loaded")
        
        return True
        
    except Exception as e:
        st.error(f"❌ Application initialization failed: {e}")
        logger.error(f"App initialization error: {e}")
        return False

def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="Market Regime Analysis PoC",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Header
    st.title("📈 Market Regime Analysis Agent")
    st.subtitle("Agno Framework PoC - Memory, Storage, Reasoning & Streaming Validation")
    
    # Sidebar
    with st.sidebar:
        st.header("PoC Status")
        
        # Application status
        st.subheader("System Status")
        if initialize_app():
            st.success("✅ System Ready")
        else:
            st.error("❌ System Not Ready")
            st.stop()
        
        st.divider()
        
        # PoC Information
        st.subheader("PoC Information")
        st.info(f"""
        **Environment**: {settings.ENVIRONMENT}
        **Started**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        **Framework**: Agno v1.0+
        **Database**: PostgreSQL
        """)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🤖 Agent Interaction")
        
        # Placeholder for agent interface
        st.info("""
        **PoC Ready!** 
        
        This is the basic Streamlit application with:
        ✅ Database connectivity (PostgreSQL)
        ✅ Configuration management
        ✅ Application structure
        ✅ Error handling
        
        Next phase will add:
        - Agno agent integration
        - Tool integrations (FRED, YFinance, DuckDuckGo)
        - Memory and reasoning capabilities
        - Streaming responses
        """)
        
        # Simple interaction for testing
        if st.button("Test Database Connection"):
            try:
                # Test database with a simple query
                results = db_manager.execute_query("SELECT COUNT(*) as table_count FROM information_schema.tables WHERE table_schema = 'public'")
                st.success(f"Database test successful! Found {results[0]['table_count']} tables.")
            except Exception as e:
                st.error(f"Database test failed: {e}")
    
    with col2:
        st.header("📊 PoC Metrics")
        
        # Basic metrics display
        metrics_data = {
            "Database Tables": 4,  # conversations, messages, analysis_results, tool_executions
            "Environment": settings.ENVIRONMENT,
            "Log Level": settings.LOG_LEVEL,
            "Port": settings.STREAMLIT_SERVER_PORT
        }
        
        for key, value in metrics_data.items():
            st.metric(label=key, value=value)
        
        st.divider()
        
        st.subheader("🎯 PoC Validation Goals")
        st.markdown("""
        - **Memory**: ✅ Database schema ready
        - **Storage**: ✅ PostgreSQL configured  
        - **Reasoning**: ⏳ Agno integration pending
        - **Streaming**: ⏳ Streamlit ready for streaming
        """)

if __name__ == "__main__":
    main()