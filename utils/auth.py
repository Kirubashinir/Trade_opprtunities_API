"""Authentication utilities for JWT token management."""

from datetime import datetime, timedelta
from typing import Optional
import jwt
from app.config import settings
import logging
import hashlib

logger = logging.getLogger(__name__)


class AuthManager:
    """Manages JWT token creation and validation."""
    
    @staticmethod
    def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token.
        
        Args:
            user_id: User identifier
            expires_delta: Optional token expiration time delta
            
        Returns:
            JWT token string
        """
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        payload = {
            "sub": user_id,
            "exp": expire,
            "iat": datetime.utcnow()
        }
        
        try:
            encoded_jwt = jwt.encode(
                payload,
                settings.SECRET_KEY,
                algorithm=settings.ALGORITHM
            )
            logger.info(f"Created access token for user {user_id}")
            return encoded_jwt
        except Exception as e:
            logger.error(f"Failed to create access token: {str(e)}")
            raise
    
    @staticmethod
    def verify_token(token: str) -> Optional[str]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            User ID if valid, None if invalid
        """
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            user_id: str = payload.get("sub")
            if user_id is None:
                logger.warning("Token missing user ID")
                return None
            return user_id
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except jwt.JWTError as e:
            logger.warning(f"Invalid token: {str(e)}")
            return None
    
    @staticmethod
    def create_guest_token() -> str:
        """
        Create a token for guest users.
        
        Returns:
            JWT token string for guest
        """
        guest_id = f"guest_{hashlib.md5(str(datetime.utcnow()).encode()).hexdigest()[:8]}"
        return AuthManager.create_access_token(guest_id)


auth_manager = AuthManager()
