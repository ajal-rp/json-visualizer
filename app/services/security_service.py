from datetime import datetime, timezone, timedelta
import jwt
import logging

from app.core.config import settings
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class TokenService:

    @staticmethod
    def create_access_token(data: dict, expires_minutes: int = None) -> dict:
        """Create JWT access token with expiration using PyJWT"""
        to_encode = data.copy()

        # ✅ Calculate expiration time correctly
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

        to_encode.update({"exp": expire})

        try:
            # ✅ Use correct jwt.encode() syntax for PyJWT
            encoded_jwt = jwt.encode(
                to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
            )

            return {
                "access_token": encoded_jwt,
                "token_type": "bearer",
                "expires_in": (expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES)
                * 60,
            }
        except Exception as e:
            logger.error(f"❌ Failed to create access token: {str(e)}")
            raise

    @staticmethod
    def verify_token(token: str) -> dict:
        """Verify JWT token and return payload"""
        try:
            # ✅ Use jwt.decode() to verify token
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
            )
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("⏰ Token has expired")
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError as e:
            logger.warning(f"❌ Invalid token: {str(e)}")
            raise ValueError("Invalid token")


class TokenOut(BaseModel):
    """Token response schema"""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Expiration time in seconds")
