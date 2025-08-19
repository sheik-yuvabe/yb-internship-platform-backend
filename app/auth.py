import os
from fastapi import APIRouter, HTTPException, Header
from supabase import create_client, Client
from typing import Dict, Annotated
from uuid import UUID
from pydantic import BaseModel, EmailStr
from sqlmodel import Session
from .database import engine
from .jwt import create_access_token, verify_access_token

# Load environment variables
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase URL and Key must be set as environment variables.")

# Create a Supabase client instance
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

router = APIRouter()

# --- Pydantic Models for API Requests ---

class UserAuth(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: UUID

# --- FastAPI Dependencies ---

def get_session():
    with Session(engine) as session:
        yield session

def get_current_user_id(authorization: Annotated[str, Header()]) -> UUID:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # The header is in the format "Bearer <token>", so we split to get the token part
    token = authorization.split(" ")[1]
    user_id_str = verify_access_token(token, credentials_exception)
    return UUID(user_id_str)

# --- Authentication Endpoints ---

@router.post("/auth/signup")
def signup_user(user: UserAuth) -> Dict[str, str]:
    try:
        supabase.auth.sign_up({"email": user.email, "password": user.password})
    except Exception as e:
        raise HTTPException(status_code=400, detail="Error during user signup")

    return {"message": "User signup successful!"}


@router.post("/auth/login", response_model=TokenResponse)
def login_user(user: UserAuth) -> TokenResponse:
    try:
        response = supabase.auth.sign_in_with_password({"email": user.email, "password": user.password})
        
        if not response.user:
            raise HTTPException(status_code=400, detail="Invalid email or password")

        access_token = create_access_token(data={"sub": str(response.user.id)})
        
        return {
            "access_token": access_token, 
            "token_type": "bearer",
            "user_id": response.user.id
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid email or password")