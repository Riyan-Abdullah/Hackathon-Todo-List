"""
Authentication service: registration, login verification, and JWT issuance.
"""

from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.core.security import create_access_token, hash_password, verify_password
from app.models.entities import TokenResponse, User, UserCreate, UserLogin, UserRead


def register_user(session: Session, payload: UserCreate) -> TokenResponse:
    """Create a new user account and return a JWT token."""
    existing = session.exec(select(User).where(User.email == payload.email)).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    assert user.id is not None
    token = create_access_token(user.id, user.email)
    return TokenResponse(
        access_token=token,
        user=UserRead(id=user.id, email=user.email, full_name=user.full_name),
    )


def authenticate_user(session: Session, payload: UserLogin) -> TokenResponse:
    """Verify user credentials and issue a JWT token."""
    user = session.exec(select(User).where(User.email == payload.email)).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    assert user.id is not None
    token = create_access_token(user.id, user.email)
    return TokenResponse(
        access_token=token,
        user=UserRead(id=user.id, email=user.email, full_name=user.full_name),
    )
