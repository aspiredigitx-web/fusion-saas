"""
Supabase Client Initialization
Compatible with Supabase Python SDK 2.4.0
"""
from supabase import create_client, Client
from app.core.config import settings
from app.utils.logger import logger
from typing import Optional

supabase: Optional[Client] = None

try:
    # Create Supabase client using environment variables
    # Supabase 2.4.0: create_client(url, key) - no additional arguments
    if settings.SUPABASE_URL and settings.SUPABASE_KEY:
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        logger.info("Supabase client initialized successfully")
    else:
        logger.warning("Supabase credentials not configured, client not initialized")
except Exception as e:
    logger.error(f"Failed to initialize Supabase client: {str(e)}")
    supabase = None





