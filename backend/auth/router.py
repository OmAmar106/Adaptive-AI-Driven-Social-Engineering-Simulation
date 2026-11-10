import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.Redis.rate_limiter import rate_limit

from .database import get_db
from .models import User
from .schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from .security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

login_rate_limit=rate_limit(limit=5, window_seconds=60, key_prefix="auth-login",)
router = APIRouter(prefix="/auth", tags=["auth"])
security=HTTPBearer()


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.user_id == payload.user_id))
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")

    user = User(
        user_id=payload.user_id,
        user_type="user",
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse(user_id=user.user_id, user_type=user.user_type)


@router.post("/login", response_model=TokenResponse)
def login(
        payload: LoginRequest, 
        _:None = Depends(login_rate_limit),
        db: Session = Depends(get_db),
    ):
    user = db.scalar(select(User).where(User.user_id == payload.user_id))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid user id or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(
        access_token=create_access_token(user.user_id, user.user_type)
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)
):
    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token=credentials.credentials
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_error
    except jwt.InvalidTokenError:
        raise credentials_error

    user = db.scalar(select(User).where(User.user_id == user_id))
    if user is None:
        raise credentials_error

    return UserResponse(user_id=user.user_id, user_type=user.user_type)


def require_admin(user=Depends(get_current_user)):
    if user.user_type != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


@router.get("/me", response_model=UserResponse)
def me(user=Depends(get_current_user)):
    return user
