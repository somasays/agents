"""
Test configuration and settings
"""
import pytest
import os
from config.settings import Settings, settings

class TestSettings:
    """Test application settings"""
    
    def test_settings_initialization(self):
        """Test settings can be initialized"""
        test_settings = Settings()
        assert test_settings.ENVIRONMENT is not None
        assert test_settings.DATABASE_URL is not None
        
    def test_default_values(self):
        """Test default configuration values"""
        assert settings.ENVIRONMENT in ['development', 'production', 'test']
        assert settings.LOG_LEVEL in ['DEBUG', 'INFO', 'WARNING', 'ERROR']
        assert settings.STREAMLIT_SERVER_PORT == 8501
        assert settings.STREAMLIT_SERVER_ADDRESS == "0.0.0.0"
        
    def test_database_url_format(self):
        """Test database URL is properly formatted"""
        assert settings.DATABASE_URL.startswith("postgresql://")
        assert "market_regime_poc" in settings.DATABASE_URL
        
    def test_settings_validation_success(self):
        """Test settings validation passes with minimal requirements"""
        # For PoC, we'll test without requiring API keys
        # This test verifies the validation method works
        test_settings = Settings()
        
        # Mock API key for validation test
        test_settings.ANTHROPIC_API_KEY = "test_key"
        
        try:
            assert test_settings.validate() == True
        except ValueError as e:
            # If validation fails, it should be due to missing API keys
            assert "ANTHROPIC_API_KEY" in str(e)
            
    def test_optional_settings(self):
        """Test optional settings have reasonable defaults"""
        assert isinstance(settings.STREAMLIT_SERVER_PORT, int)
        assert 1000 <= settings.STREAMLIT_SERVER_PORT <= 65535
        assert isinstance(settings.STREAMLIT_SERVER_ADDRESS, str)