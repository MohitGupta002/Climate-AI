"""
Auth API routes: register, login, logout, get current user, update preferences.
"""

import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, field_validator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from db.database import get_db
from db.models import User
from core.auth import hash_password, verify_password, create_access_token, decode_token

router = APIRouter()
security = HTTPBearer(auto_error=False)


# ─── Request / Response Schemas ───────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    preferred_language: str = "auto"

    @field_validator("username")
    @classmethod
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        if not v.replace("_", "").isalnum():
            raise ValueError("Username can only contain letters, numbers, and underscores")
        return v.lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    preferred_language: str
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── Auth Dependency ──────────────────────────────────────────────────────────

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    """
    Extracts and validates JWT token from Authorization header.
    Returns None (not raises) for anonymous access — routes decide behaviour.
    """
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    if not payload:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    result = await db.execute(select(User).where(User.id == int(user_id)))
    return result.scalar_one_or_none()


async def require_auth(
    user: User | None = Depends(get_current_user),
) -> User:
    """Raises 401 if user is not authenticated."""
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in.",
        )
    return user


# ─── Routes ───────────────────────────────────────────────────────────────────

@router.post("/auth/register", response_model=TokenResponse, status_code=201, tags=["Auth"])
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    # Check email uniqueness
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Email already registered.")

    # Check username uniqueness
    existing_u = await db.execute(select(User).where(User.username == req.username))
    if existing_u.scalar_one_or_none():
        raise HTTPException(400, "Username already taken.")

    user = User(
        email=req.email,
        username=req.username,
        hashed_password=hash_password(req.password),
        preferred_language=req.preferred_language,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/auth/login", response_model=TokenResponse, tags=["Auth"])
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login with email and password, returns JWT."""
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/auth/me", response_model=UserResponse, tags=["Auth"])
async def get_me(user: User = Depends(require_auth)):
    """Get current authenticated user profile."""
    return UserResponse.model_validate(user)


@router.patch("/auth/preferences", response_model=UserResponse, tags=["Auth"])
async def update_preferences(
    language: str,
    user: User = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Update user language preference (en / hi / auto)."""
    if language not in ("en", "hi", "auto"):
        raise HTTPException(400, "Language must be 'en', 'hi', or 'auto'.")
    user.preferred_language = language
    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user)
