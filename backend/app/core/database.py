"""
Database connection layer with async pooling
"""
from supabase import create_client, Client
from app.core.config import settings
from app.utils.logger import logger
from typing import Optional
from functools import lru_cache


class DatabaseService:
    """Service layer base for database operations"""
    
    def __init__(self, client: Optional[Client] = None):
        """Initialize database service with Supabase client"""
        self.client = client or self._get_supabase_client()
    
    @staticmethod
    @lru_cache()
    def _get_supabase_client() -> Client:
        """Get cached Supabase client instance"""
        try:
            # Supabase 2.4.0: create_client(url, key) - no additional arguments
            client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
            logger.info("Database client initialized successfully")
            return client
        except Exception as e:
            logger.error(f"Failed to initialize database client: {str(e)}")
            raise
    
    def get_table(self, table_name: str):
        """Get table reference"""
        return self.client.table(table_name)
    
    def query(self, table_name: str):
        """Get query builder for table"""
        return self.client.table(table_name)


# Global database service instance
db_service = DatabaseService()


def get_db() -> DatabaseService:
    """Dependency to get database service"""
    return db_service

