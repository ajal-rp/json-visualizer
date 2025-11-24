from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import uuid
from app.core.database import get_db
from app.schemas.schema_user import SchemaUserService
from app.services.security_service import TokenService, TokenOut

router = APIRouter()


class RegisterUserRequest(BaseModel):
    """User registration request schema"""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    conformPassword: str = Field(..., min_length=8, description="Confirm password")


class LoginUserRequest(BaseModel):
    """User registration request schema"""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")


@router.post("/register", status_code=status.HTTP_201_CREATED, tags=["Authentication"])
def register_user(request: RegisterUserRequest, db: Session = Depends(get_db)):
    """
    Register a new user

    - **email**: User email address (must be unique)
    - **password**: Password (minimum 8 characters)
    - **conformPassword**: Confirm password (must match password)
    """
    # Validate email
    if not request.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email is required"
        )

    # Validate password
    if not request.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Password is required"
        )

    # Validate confirm password
    if not request.conformPassword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Confirm password is required",
        )

    # Check passwords match
    if request.password != request.conformPassword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password and confirm password must match",
        )

    # Create user via service
    try:
        service = SchemaUserService(db, request)
        result = service._save()
        return {
            "status": "success",
            "message": "User registered successfully",
            "data": result,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}",
        )


@router.post("/login", status_code=status.HTTP_200_OK, tags=["Authentication"])
def login_user(request: LoginUserRequest, db: Session = Depends(get_db)):
    """
    Login user
    - **email**: User email address (must be unique)
    - **password**: Password (minimum 8 characters)
    """
    # Validate email
    if not request.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email is required"
        )

    # Validate password
    if not request.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Password is required"
        )

    try:
        service = SchemaUserService(db, request)

        user = service.get_user_details(request.email)

        if not user:
            return {
                "status": "fail",
                "message": "Unauthorised",
                "data": None,
            }

        print(f"Password checking {user.password_hash}")
        check_password = service._validate_password(
            user.password_hash, request.password
        )

        if not check_password:
            return {
                "status": "fail",
                "message": "Unauthorised",
                "data": None,
            }

        # ✅ Convert UUID to string for JSON serialization
        token = TokenService.create_access_token(
            {"user_id": str(user.id), "email": user.email}
        )

        return token

    except Exception as e:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}",
        )
