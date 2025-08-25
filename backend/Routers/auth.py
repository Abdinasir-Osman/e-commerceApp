from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from Models.models import User
from Schemas.schemas import UserCreate, UserLogin, UserResponse, UserWithToken, UserUpdate
from Controllers.auth import get_password_hash, authenticate_user, create_access_token, get_current_active_user
from Utilities.utils import validate_phone_number, format_phone_number

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserWithToken)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Register a new user"""
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check if phone already exists (if provided)
    if user_data.phone:
        if not validate_phone_number(user_data.phone):
            raise HTTPException(status_code=400, detail="Invalid phone number format")
        
        formatted_phone = format_phone_number(user_data.phone)
        existing_phone = db.query(User).filter(User.phone == formatted_phone).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail="Phone number already registered")
    else:
        formatted_phone = None
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        name=user_data.name,
        email=user_data.email,
        phone=formatted_phone,
        password_hash=hashed_password,
        role="customer"  # Default role
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/login", response_model=UserWithToken)
def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """Login user"""
    user = authenticate_user(db, user_credentials.email, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user profile"""
    return current_user

@router.put("/me", response_model=UserResponse)
def update_current_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update current user profile"""
    # Update fields
    if user_data.name is not None:
        current_user.name = user_data.name
    
    if user_data.phone is not None:
        if not validate_phone_number(user_data.phone):
            raise HTTPException(status_code=400, detail="Invalid phone number format")
        
        formatted_phone = format_phone_number(user_data.phone)
        # Check if phone is already used by another user
        existing_phone = db.query(User).filter(
            User.phone == formatted_phone,
            User.id != current_user.id
        ).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail="Phone number already registered")
        
        current_user.phone = formatted_phone
    
    db.commit()
    db.refresh(current_user)
    return current_user

@router.post("/logout")
def logout():
    """Logout user (client should discard token)"""
    return {"message": "Successfully logged out"}


