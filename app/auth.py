from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session
from typing import Dict
from passlib.context import CryptContext

from .models import User  # Import our User model
from .database import engine
from .jwt import create_access_token # Import the new function

# Create a password context for hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Utility functions for password hashing and verification
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

router = APIRouter()

# Dependency to get a database session
def get_session():
    with Session(engine) as session:
        yield session

@router.post("/auth/signup")
def signup_user(user: User, session: Session = Depends(get_session)) -> Dict[str, str]:
    # Check if a user with this email already exists
    existing_user = session.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash the password
    user.hashed_password = get_password_hash(user.hashed_password)
    
    # Save the new user to the database
    session.add(user)
    session.commit()
    session.refresh(user)

    return {"message": "User signup successful!"}


@router.post("/auth/login")
def login_user(user: User, session: Session = Depends(get_session)):
    # Find the user by their email
    db_user = session.query(User).filter(User.email == user.email).first()
    
    if not db_user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    # Verify the password
    if not verify_password(user.hashed_password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    # Generate the access token
    access_token = create_access_token(data={"sub": str(db_user.id)})
    
    return {"access_token": access_token, "token_type": "bearer"}

    # Placeholder for token generation
    # return {"message": "Login successful!"}