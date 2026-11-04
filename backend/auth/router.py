import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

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

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.user_id == payload.user_id))
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")

    user = User(
        user_id=payload.user_id,
        user_type=payload.user_type,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    return UserResponse(user_id=user.user_id, user_type=user.user_type)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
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

@router.post("/token", response_model=TokenResponse)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.scalar(
        select(User).where(User.user_id == form_data.username)
    )

    if user is None or not verify_password(
        form_data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid user id or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(
        access_token=create_access_token(
            user.user_id, user.user_type
        )
    )


def get_current_user(
    token=Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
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
