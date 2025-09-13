"""
Test main Streamlit application
"""
import pytest
import sys
from unittest.mock import Mock, patch

class TestAppImports:
    """Test application imports and basic functionality"""
    
    def test_app_imports(self):
        """Test that app.py can be imported without Streamlit running"""
        # Mock streamlit to avoid GUI initialization during tests
        mock_st = Mock()
        with patch.dict('sys.modules', {'streamlit': mock_st}):
            import app
            assert hasattr(app, 'main')
            assert hasattr(app, 'initialize_app')
            
    def test_initialize_app_function_exists(self):
        """Test that initialize_app function is defined"""
        with patch.dict('sys.modules', {'streamlit': Mock()}):
            from app import initialize_app
            assert callable(initialize_app)
            
    def test_main_function_exists(self):
        """Test that main function is defined"""
        with patch.dict('sys.modules', {'streamlit': Mock()}):
            from app import main
            assert callable(main)

class TestApplicationLogic:
    """Test core application logic without Streamlit UI"""
    
    def test_database_integration_in_app(self):
        """Test that app can access database functionality"""
        from config.database import db_manager
        
        # Test database connection works from app perspective
        assert db_manager.test_connection()
        
        # Test basic query that app might use
        results = db_manager.execute_query(
            "SELECT COUNT(*) as count FROM information_schema.tables WHERE table_schema = %s", 
            ('public',)
        )
        assert results[0]['count'] >= 4  # Should have at least our 4 tables
        
    def test_settings_integration_in_app(self):
        """Test that app can access settings"""
        from config.settings import settings
        
        # Test settings that app uses
        assert settings.DATABASE_URL is not None
        assert settings.ENVIRONMENT is not None
        assert isinstance(settings.STREAMLIT_SERVER_PORT, int)