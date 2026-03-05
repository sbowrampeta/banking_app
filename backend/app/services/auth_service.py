from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.security.auth import hash_password, verify_password, create_access_token
from app.schemas.user import UserCreate, UserLogin
from fastapi import HTTPException, status
import uuid

def register_user(db: Session, user_data: UserCreate) -> User:
    """Register new user"""
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hash_password(user_data.password),
        role=UserRole.CUSTOMER
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def authenticate_user(db: Session, login_data: UserLogin) -> User:
    """Authenticate user and return user object"""
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    return user

def create_user_token(user: User) -> str:
    """Create JWT token for user"""
    return create_access_token(data={"sub": user.id, "email": user.email})
