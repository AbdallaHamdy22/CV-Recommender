# backend/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.database import get_db
from core.auth import hash_password, verify_password, create_access_token
from models.user import User
from models.schemas import RegisterRequest, LoginResponse, UserResponse, LoginRequest

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """
    Creates a new user account.

    Flow:
    1. Check email isn't already taken
    2. Hash the password
    3. Save to DB
    4. Return safe user representation (no password)
    """
    # 1. Check for duplicate email
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # 2. Hash password — never store raw
    new_user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password)
    )

    # 3. Save to DB
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # refreshes instance with DB-generated id + created_at

    # 4. Return safe user shape
    return new_user

@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticates a user and returns a JWT token."""
    user = db.query(User).filter(User.email == payload.email).first()
    
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    token = create_access_token({"sub": str(user.id)})
    return LoginResponse(access_token=token)

from core.auth import get_current_user
@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Returns the currently authenticated user's profile.
    Protected route — requires valid JWT in Authorization header.
    Useful for the React frontend to hydrate the auth context on load.
    """
    return current_user