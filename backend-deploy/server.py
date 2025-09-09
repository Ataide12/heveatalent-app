from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
import requests
import hmac
import hashlib
import json
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt

# Environment Variables - Railway will provide these
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'heveatalent_production')
port = int(os.environ.get('PORT', 8001))

# MongoDB connection
client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

# Create the main app
app = FastAPI(
    title="HeveaTalent API",
    description="API completa para plataforma de heveicultura brasileira",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Railway will handle this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# JWT settings
JWT_SECRET = os.environ.get('JWT_SECRET', 'heveatalent-jwt-secret-production-2024')
JWT_ALGORITHM = 'HS256'

# Security
security = HTTPBearer()

# User Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    user_type: str  # "employer" or "professional"
    phone: Optional[str] = None
    company: Optional[str] = None  # For employers
    experience_years: Optional[int] = None  # For professionals
    specialization: Optional[str] = None  # For professionals

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str
    email: str
    name: str
    user_type: str
    phone: Optional[str] = None
    company: Optional[str] = None
    experience_years: Optional[int] = None
    specialization: Optional[str] = None
    created_at: datetime
    achievements: List[str] = []
    stats: dict = {}

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "HeveaTalent API Online!",
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/health")
async def health_check():
    try:
        # Test database connection
        await db.admin.command('ping')
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

# Authentication Functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_jwt_token(user_data: dict) -> str:
    payload = {
        'user_id': user_data['id'],
        'email': user_data['email'],
        'user_type': user_data['user_type'],
        'exp': datetime.now(timezone.utc) + timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get('user_id')
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id})
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        
        return User(**user)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication Endpoints
@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user_id = str(uuid.uuid4())
    hashed_password = hash_password(user_data.password)
    
    new_user = {
        "id": user_id,
        "email": user_data.email,
        "password": hashed_password,
        "name": user_data.name,
        "user_type": user_data.user_type,
        "phone": user_data.phone,
        "company": user_data.company,
        "experience_years": user_data.experience_years,
        "specialization": user_data.specialization,
        "created_at": datetime.now(timezone.utc),
        "achievements": ["welcome"],
        "stats": {
            "total_ratings": 0,
            "average_rating": 0.0,
            "completed_jobs": 0
        }
    }
    
    await db.users.insert_one(new_user)
    
    # Remove password from response
    del new_user["password"]
    token = create_jwt_token(new_user)
    
    return {
        "message": "User registered successfully",
        "user": User(**new_user),
        "token": token
    }

@api_router.post("/auth/login")
async def login(login_data: UserLogin):
    # Find user
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Remove password from response
    del user["password"]
    token = create_jwt_token(user)
    
    return {
        "message": "Login successful",
        "user": User(**user),
        "token": token
    }

@api_router.get("/auth/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {"user": current_user}

# Basic Demo Endpoints
@api_router.get("/demo")
async def demo_status():
    return {
        "message": "HeveaTalent Demo funcionando!",
        "features": [
            "Calendário de sangria",
            "Sistema de profissionais",
            "Marketplace agrícola",
            "Planos premium"
        ],
        "status": "100% operacional",
        "backend": "FastAPI + MongoDB",
        "deployment": "Railway + MongoDB Atlas"
    }

# Include the API router
app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)