"""
Minimal Authentication Service with JWT
"""
from typing import Dict, Any
from datetime import datetime, timedelta
from supabase import Client
from app.core.supabase_client import supabase
from app.core.config import settings
from app.utils.logger import logger
from fastapi import HTTPException, status
import jwt


class AuthService:
    """Minimal service for authentication with JWT tokens."""
    
    def __init__(self, client: Client = None):
        self.client = client or supabase
    
    def _generate_jwt_token(self, user_id: str, email: str) -> str:
        """Generate JWT token for user."""
        expiration = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
        payload = {
            "sub": user_id,
            "email": email,
            "exp": expiration
        }
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
        return token
    
    async def sign_up(
        self,
        email: str,
        password: str,
        business_name: str
    ) -> Dict[str, Any]:
        """
        Sign up a new user and store in Supabase.
        
        Args:
            email: User email
            password: User password
            business_name: Business name
            
        Returns:
            Dictionary with token and user data
        """
        try:
            # Create user in Supabase Auth
            auth_response = self.client.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "data": {
                        "business_name": business_name
                    }
                }
            })
            
            if not auth_response.user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to create user"
                )
            
            user_id = auth_response.user.id
            
            # Store user data in users table
            try:
                self.client.table("users").insert({
                    "id": user_id,
                    "email": email,
                    "business_name": business_name
                }).execute()
            except Exception as e:
                logger.warning(f"Could not insert into users table: {str(e)}")
                # Continue even if table insert fails (table might not exist yet)
            
            # Generate JWT token
            token = self._generate_jwt_token(user_id, email)
            
            logger.info(f"User signed up: {email}")
            return {
                "token": token,
                "user": {
                    "id": user_id,
                    "email": email,
                    "business_name": business_name
                }
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Sign up error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Sign up failed: {str(e)}"
            )
    
    async def login(
        self,
        email: str,
        password: str
    ) -> Dict[str, Any]:
        """
        Login user and generate JWT token.
        
        Args:
            email: User email
            password: User password
            
        Returns:
            Dictionary with token and user data
        """
        try:
            # Authenticate with Supabase
            auth_response = self.client.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if not auth_response.user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            user_id = auth_response.user.id
            user_email = auth_response.user.email
            
            # Get business_name from users table or metadata
            business_name = None
            try:
                user_data = self.client.table("users").select("business_name").eq("id", user_id).execute()
                if user_data.data and len(user_data.data) > 0:
                    business_name = user_data.data[0].get("business_name")
                elif auth_response.user.user_metadata:
                    business_name = auth_response.user.user_metadata.get("business_name")
            except Exception as e:
                logger.warning(f"Could not fetch business_name: {str(e)}")
                if auth_response.user.user_metadata:
                    business_name = auth_response.user.user_metadata.get("business_name")
            
            # Generate JWT token
            token = self._generate_jwt_token(user_id, user_email)
            
            logger.info(f"User logged in: {email}")
            return {
                "token": token,
                "user": {
                    "id": user_id,
                    "email": user_email,
                    "business_name": business_name
                }
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Login failed: {str(e)}"
            )


# Create singleton instance
auth_service = AuthService()
