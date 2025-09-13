"""
Test database configuration and connectivity
"""
import pytest
from config.database import DatabaseManager, db_manager
from config.settings import settings

class TestDatabaseManager:
    """Test DatabaseManager functionality"""
    
    def test_database_manager_initialization(self):
        """Test DatabaseManager can be initialized"""
        db = DatabaseManager()
        assert db.database_url == settings.DATABASE_URL
        
    def test_database_connection(self):
        """Test database connectivity"""
        assert db_manager.test_connection(), "Database connection should work"
        
    def test_execute_query(self):
        """Test executing SELECT queries"""
        # Test basic query
        results = db_manager.execute_query("SELECT 1 as test_value")
        assert len(results) == 1
        assert results[0]['test_value'] == 1
        
    def test_schema_tables_exist(self):
        """Test that required database tables exist"""
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = %s 
        ORDER BY table_name
        """
        results = db_manager.execute_query(query, ('public',))
        
        table_names = [row['table_name'] for row in results]
        expected_tables = ['analysis_results', 'conversations', 'messages', 'tool_executions']
        
        for table in expected_tables:
            assert table in table_names, f"Table {table} should exist in database"
            
    def test_execute_command_insert(self):
        """Test executing INSERT commands"""
        # Insert a test conversation
        insert_query = """
        INSERT INTO conversations (session_id, metadata) 
        VALUES (%s, %s)
        RETURNING id
        """
        
        # Use execute_query for RETURNING clause
        results = db_manager.execute_query(
            insert_query, 
            ('test_session_123', '{"test": true}')
        )
        
        assert len(results) == 1
        conversation_id = results[0]['id']
        assert isinstance(conversation_id, int)
        
        # Clean up
        db_manager.execute_command(
            "DELETE FROM conversations WHERE id = %s",
            (conversation_id,)
        )