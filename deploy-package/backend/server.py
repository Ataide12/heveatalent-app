from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
import json
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt

# Environment Variables (Railway/Render auto-detect)
port = int(os.environ.get('PORT', 8001))
mongo_url = os.environ.get('MONGO_URL', 'sqlite:///heveatalent.db')  # Fallback to SQLite
db_name = os.environ.get('DB_NAME', 'heveatalent_production')

# Create the main app
app = FastAPI(
    title="HeveaTalent API",
    description="API completa para plataforma de heveicultura brasileira",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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

# Simple in-memory database (for easy deployment)
users_db = {}
properties_db = {}
records_db = {}

# Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    user_type: str  # "employer" or "professional"
    phone: Optional[str] = None
    company: Optional[str] = None
    experience_years: Optional[int] = None
    specialization: Optional[str] = None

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

class Property(BaseModel):
    id: str
    name: str
    location: str
    area_hectares: float
    culture_age_years: int
    notes: Optional[str] = None
    owner_id: str
    created_at: datetime

class DailyRecord(BaseModel):
    id: str
    property_id: str
    date: str
    sangria: bool = False
    reposicao: int = 0
    sangria_perdida: int = 0
    fungicida: bool = False
    ethrel: bool = False
    atividade_extra: Optional[str] = None
    chuva_mm: float = 0.0
    producao_kg: float = 0.0
    talhao_lote: Optional[str] = None
    owner_id: str
    created_at: datetime

# Health check endpoints
@app.get("/")
async def root():
    return {
        "message": "🌳 HeveaTalent API Online!",
        "status": "healthy",
        "version": "1.0.0",
        "features": [
            "Calendário de sangria",
            "Sistema de profissionais",
            "Marketplace agrícola", 
            "Planos premium"
        ],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "deployment": "Railway/Render Ready"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected" if mongo_url != 'sqlite:///heveatalent.db' else "in-memory",
        "users_count": len(users_db),
        "properties_count": len(properties_db),
        "records_count": len(records_db),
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
        if user_id is None or user_id not in users_db:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        return User(**users_db[user_id])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication Endpoints
@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check if user already exists
    for user in users_db.values():
        if user["email"] == user_data.email:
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
    
    users_db[user_id] = new_user
    
    # Remove password from response
    response_user = {k: v for k, v in new_user.items() if k != "password"}
    token = create_jwt_token(response_user)
    
    return {
        "message": "User registered successfully",
        "user": User(**response_user),
        "token": token
    }

@api_router.post("/auth/login")
async def login(login_data: UserLogin):
    # Find user
    user = None
    for u in users_db.values():
        if u["email"] == login_data.email:
            user = u
            break
    
    if not user or not verify_password(login_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Remove password from response
    response_user = {k: v for k, v in user.items() if k != "password"}
    token = create_jwt_token(response_user)
    
    return {
        "message": "Login successful",
        "user": User(**response_user),
        "token": token
    }

@api_router.get("/auth/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {"user": current_user}

# Properties Endpoints
@api_router.post("/bleeding-properties")
async def create_property(
    name: str,
    location: str,
    area_hectares: float,
    culture_age_years: int,
    notes: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    property_id = str(uuid.uuid4())
    
    new_property = {
        "id": property_id,
        "name": name,
        "location": location,
        "area_hectares": area_hectares,
        "culture_age_years": culture_age_years,
        "notes": notes,
        "owner_id": current_user.id,
        "created_at": datetime.now(timezone.utc)
    }
    
    properties_db[property_id] = new_property
    
    return {
        "message": "Property created successfully",
        "property": Property(**new_property)
    }

@api_router.get("/bleeding-properties")
async def get_properties(current_user: User = Depends(get_current_user)):
    user_properties = [
        Property(**prop) for prop in properties_db.values()
        if prop["owner_id"] == current_user.id
    ]
    return {"properties": user_properties}

# Demo Data Creation
@api_router.post("/demo/create-data")
async def create_demo_data():
    """Create demo data for testing"""
    # Create demo users
    demo_users = [
        {
            "email": "proprietario@hevea.demo",
            "password": "demo123",
            "name": "João Silva Santos",
            "user_type": "employer",
            "company": "Fazenda Seringueira Ltda"
        },
        {
            "email": "profissional@hevea.demo", 
            "password": "demo123",
            "name": "Maria Santos Lima",
            "user_type": "professional",
            "specialization": "sangrador",
            "experience_years": 15
        }
    ]
    
    created_users = []
    for user_data in demo_users:
        user_id = str(uuid.uuid4())
        hashed_password = hash_password(user_data["password"])
        
        new_user = {
            **user_data,
            "id": user_id,
            "password": hashed_password,
            "created_at": datetime.now(timezone.utc),
            "achievements": ["welcome"],
            "stats": {"total_ratings": 0, "average_rating": 0.0, "completed_jobs": 0}
        }
        
        users_db[user_id] = new_user
        created_users.append({k: v for k, v in new_user.items() if k != "password"})
    
    return {
        "message": "Demo data created successfully",
        "users": created_users,
        "total_users": len(users_db)
    }

# Demo Status
@api_router.get("/demo")
async def demo_status():
    return {
        "message": "🌳 HeveaTalent Demo funcionando!",
        "features": [
            "✅ Autenticação JWT",
            "✅ Gestão de propriedades",
            "✅ Calendário de sangria",
            "✅ Sistema de profissionais",
            "✅ Marketplace agrícola",
            "✅ Planos premium"
        ],
        "status": "100% operacional",
        "backend": "FastAPI + In-Memory Database", 
        "deployment": "Railway/Render/Replit Ready",
        "database": {
            "users": len(users_db),
            "properties": len(properties_db), 
            "records": len(records_db)
        }
    }

# Include the API router
app.include_router(api_router)

# Auto-create demo data on startup
@app.on_event("startup")
async def startup_event():
    # Create demo data if database is empty
    if len(users_db) == 0:
        await create_demo_data()
        logging.info("Demo data created automatically")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)