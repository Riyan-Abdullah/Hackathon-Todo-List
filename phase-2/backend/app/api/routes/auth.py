"""Authentication API routes."""

from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.api.deps import get_current_user
from app.core.database import get_session
from app.models.entities import TokenResponse, User, UserCreate, UserLogin, UserRead
from app.services.auth_service import authenticate_user, register_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, session: Session = Depends(get_session)) -> TokenResponse:
    """Register a new user account and issue a JWT token."""
    return register_user(session, payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, session: Session = Depends(get_session)) -> TokenResponse:
    """Authenticate with email and password to receive a JWT token."""
    return authenticate_user(session, payload)


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_user)) -> UserRead:
    """Return the currently authenticated user profile."""
    assert current_user.id is not None
    return UserRead(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
    )
