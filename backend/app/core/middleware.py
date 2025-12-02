"""
Security middleware for Bearer token validation
"""
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from app.core.supabase_client import supabase
from app.utils.logger import logger


security = HTTPBearer()


async def get_current_user_token(credentials: HTTPAuthorizationCredentials = security) -> str:
    """
    Extract and validate Bearer token from request
    Returns the token string
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = credentials.credentials
    
    # Validate token with Supabase
    try:
        user = supabase.auth.get_user(token)
        if not user or not user.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return token
    except Exception as e:
        logger.warning(f"Token validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user_id(credentials: HTTPAuthorizationCredentials = security) -> str:
    """
    Get current user ID from validated token
    """
    token = await get_current_user_token(credentials)
    try:
        user = supabase.auth.get_user(token)
        return user.user.id
    except Exception as e:
        logger.error(f"Error getting user ID: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not get user information",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(credentials: HTTPAuthorizationCredentials = security) -> dict:
    """
    Get full current user object from validated token
    """
    token = await get_current_user_token(credentials)
    try:
        user = supabase.auth.get_user(token)
        return {
            "id": user.user.id,
            "email": user.user.email,
            "user_metadata": user.user.user_metadata or {},
            "app_metadata": user.user.app_metadata or {},
        }
    except Exception as e:
        logger.error(f"Error getting user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not get user information",
            headers={"WWW-Authenticate": "Bearer"},
        )

