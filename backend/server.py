from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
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

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# JWT settings
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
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

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    user_type: str
    phone: Optional[str] = None
    company: Optional[str] = None
    experience_years: Optional[int] = None
    specialization: Optional[str] = None
    achievements: List[str] = ["welcome"]  # Simple achievements list
    stats: dict = {}  # For background analytics
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class JobPosting(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employer_id: str
    title: str
    description: str
    location: str
    salary_range: Optional[str] = None
    requirements: str
    job_type: str  # "full-time", "part-time", "contract", "seasonal"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class JobPostingCreate(BaseModel):
    title: str
    description: str
    location: str
    salary_range: Optional[str] = None
    requirements: str
    job_type: str

class WorkOffer(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    professional_id: str
    title: str
    description: str
    available_locations: str
    expected_salary: Optional[str] = None
    skills: str
    availability: str  # "immediate", "1-month", "2-months", etc.
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class WorkOfferCreate(BaseModel):
    title: str
    description: str
    available_locations: str
    expected_salary: Optional[str] = None
    skills: str
    availability: str

# Helper functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_access_token(data: dict) -> str:
    return jwt.encode(data, JWT_SECRET, algorithm=JWT_ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

# Authentication Routes
@api_router.post("/register")
async def register(user_data: UserCreate):
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create user
    user_dict = user_data.dict()
    user_dict.pop('password')
    user = User(**user_dict)
    user_doc = user.dict()
    user_doc['password'] = hashed_password
    
    await db.users.insert_one(user_doc)
    
    # Create access token
    token = create_access_token({"user_id": user.id, "user_type": user.user_type})
    
    return {"user": user, "token": token}

@api_router.post("/login")
async def login(login_data: UserLogin):
    # Find user
    user_doc = await db.users.find_one({"email": login_data.email})
    if not user_doc:
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    # Verify password
    if not verify_password(login_data.password, user_doc['password']):
        raise HTTPException(status_code=400, detail="Invalid email or password")
    
    # Create access token
    token = create_access_token({"user_id": user_doc['id'], "user_type": user_doc['user_type']})
    
    # Remove password from response
    user_doc.pop('password')
    user = User(**user_doc)
    
    return {"user": user, "token": token}

@api_router.get("/me", response_model=User)
async def get_current_user_info(current_user_id: str = Depends(get_current_user)):
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_doc.pop('password', None)
    return User(**user_doc)

# Job Posting Routes (for employers)
@api_router.post("/jobs", response_model=JobPosting)
async def create_job_posting(job_data: JobPostingCreate, current_user_id: str = Depends(get_current_user)):
    # Verify user is an employer
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'employer':
        raise HTTPException(status_code=403, detail="Only employers can post jobs")
    
    job = JobPosting(**job_data.dict(), employer_id=current_user_id)
    await db.job_postings.insert_one(job.dict())
    return job

@api_router.get("/jobs", response_model=List[JobPosting])
async def get_job_postings():
    jobs = await db.job_postings.find({"is_active": True}).to_list(100)
    return [JobPosting(**job) for job in jobs]

@api_router.get("/my-jobs", response_model=List[JobPosting])
async def get_my_jobs(current_user_id: str = Depends(get_current_user)):
    jobs = await db.job_postings.find({"employer_id": current_user_id}).to_list(100)
    return [JobPosting(**job) for job in jobs]

@api_router.delete("/jobs/{job_id}")
async def delete_job_posting(job_id: str, current_user_id: str = Depends(get_current_user)):
    # Only employer who created the job can delete it
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'employer':
        raise HTTPException(status_code=403, detail="Only employers can delete job postings")
    
    result = await db.job_postings.delete_one({"id": job_id, "employer_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Job posting not found or not authorized")
    
    return {"message": "Job posting deleted successfully"}

@api_router.put("/jobs/{job_id}/deactivate")
async def deactivate_job_posting(job_id: str, current_user_id: str = Depends(get_current_user)):
    # Alternative to deletion - just deactivate
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'employer':
        raise HTTPException(status_code=403, detail="Only employers can deactivate job postings")
    
    result = await db.job_postings.update_one(
        {"id": job_id, "employer_id": current_user_id},
        {"$set": {"is_active": False}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Job posting not found or not authorized")
    
    return {"message": "Job posting deactivated successfully"}

# Work Offer Routes (for professionals)
@api_router.post("/work-offers", response_model=WorkOffer)
async def create_work_offer(offer_data: WorkOfferCreate, current_user_id: str = Depends(get_current_user)):
    # Verify user is a professional
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'professional':
        raise HTTPException(status_code=403, detail="Only professionals can create work offers")
    
    offer = WorkOffer(**offer_data.dict(), professional_id=current_user_id)
    await db.work_offers.insert_one(offer.dict())
    return offer

@api_router.get("/work-offers", response_model=List[WorkOffer])
async def get_work_offers():
    offers = await db.work_offers.find({"is_active": True}).to_list(100)
    return [WorkOffer(**offer) for offer in offers]

@api_router.get("/my-offers", response_model=List[WorkOffer])
async def get_my_offers(current_user_id: str = Depends(get_current_user)):
    offers = await db.work_offers.find({"professional_id": current_user_id}).to_list(100)
    return [WorkOffer(**offer) for offer in offers]

@api_router.delete("/work-offers/{offer_id}")
async def delete_work_offer(offer_id: str, current_user_id: str = Depends(get_current_user)):
    # Only professional who created the offer can delete it
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'professional':
        raise HTTPException(status_code=403, detail="Only professionals can delete work offers")
    
    result = await db.work_offers.delete_one({"id": offer_id, "professional_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Work offer not found or not authorized")
    
    return {"message": "Work offer deleted successfully"}

@api_router.put("/work-offers/{offer_id}/deactivate")
async def deactivate_work_offer(offer_id: str, current_user_id: str = Depends(get_current_user)):
    # Alternative to deletion - just deactivate
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'professional':
        raise HTTPException(status_code=403, detail="Only professionals can deactivate work offers")
    
    result = await db.work_offers.update_one(
        {"id": offer_id, "professional_id": current_user_id},
        {"$set": {"is_active": False}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Work offer not found or not authorized")
    
    return {"message": "Work offer deactivated successfully"}

# Marketplace Models
class MarketplaceItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    seller_id: str
    title: str
    description: str
    category: str  # "propriedades", "ferramentas", "insumos", "defensivos", "maquinaria", "outros"
    price: float
    location: str
    contact_info: str
    images: Optional[List[str]] = []
    videos: Optional[List[str]] = []  # Support for videos
    condition: str  # "novo", "usado", "seminovo"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True
    # Featured system - SIMPLE
    featured: bool = False
    featured_until: Optional[datetime] = None
    featured_at: Optional[datetime] = None

class MarketplaceItemCreate(BaseModel):
    title: str
    description: str
    category: str
    price: float
    location: str
    contact_info: str
    condition: str
    images: Optional[List[str]] = []
    videos: Optional[List[str]] = []

# Bleeding Calendar Models - Heveicultura
class BleedingProperty(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    name: str
    location: str
    culture_age_years: int  # Anos da cultura da seringueira
    total_area_hectares: Optional[float] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class BleedingPropertyCreate(BaseModel):
    name: str
    location: str
    culture_age_years: int
    total_area_hectares: Optional[float] = None
    notes: Optional[str] = None

class BleedingDayRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    user_id: str
    date: str  # YYYY-MM-DD format
    # Atividades diárias específicas
    sangria: bool = False  # Se houve sangria
    talhao_lote_sangria: Optional[str] = None  # Talhão/lote da sangria
    reposicao: int = 0  # Número de reposições feitas
    talhao_lote_reposicao: Optional[str] = None  # Talhão/lote das reposições
    sangria_perdida: int = 0  # Número de sangrias perdidas
    talhao_lote_sangria_perdida: Optional[str] = None  # Talhão/lote das sangrias perdidas
    fungicida: bool = False  # Se aplicou fungicida
    talhao_lote_fungicida: Optional[str] = None  # Talhão/lote da aplicação de fungicida
    ethrel: bool = False  # Se aplicou ethrel
    talhao_lote_ethrel: Optional[str] = None  # Talhão/lote da aplicação de ethrel
    atividade_extra: Optional[str] = None  # Descrição da atividade extra
    chuva_mm: float = 0.0  # Chuva em milímetros
    producao_kg: float = 0.0  # Produção em kg
    # Observações gerais do dia
    observacoes: Optional[str] = None
    # Campos opcionais para controle interno (privado)
    trabalhadores: Optional[str] = None
    avaliacao_interna: Optional[str] = None
    use_internal_evaluation: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = None

class BleedingDayRecordCreate(BaseModel):
    property_id: str
    date: str
    sangria: bool = False
    talhao_lote_sangria: Optional[str] = None
    reposicao: int = 0
    talhao_lote_reposicao: Optional[str] = None
    sangria_perdida: int = 0
    talhao_lote_sangria_perdida: Optional[str] = None
    fungicida: bool = False
    talhao_lote_fungicida: Optional[str] = None
    ethrel: bool = False
    talhao_lote_ethrel: Optional[str] = None
    atividade_extra: Optional[str] = None
    chuva_mm: float = 0.0
    producao_kg: float = 0.0
    observacoes: Optional[str] = None
    # Campos opcionais para controle interno (privado)
    trabalhadores: Optional[str] = None
    avaliacao_interna: Optional[str] = None
    use_internal_evaluation: bool = False

class BleedingDayRecordUpdate(BaseModel):
    sangria: Optional[bool] = None
    talhao_lote_sangria: Optional[str] = None
    reposicao: Optional[int] = None
    talhao_lote_reposicao: Optional[str] = None
    sangria_perdida: Optional[int] = None
    talhao_lote_sangria_perdida: Optional[str] = None
    fungicida: Optional[bool] = None
    talhao_lote_fungicida: Optional[str] = None
    ethrel: Optional[bool] = None
    talhao_lote_ethrel: Optional[str] = None
    atividade_extra: Optional[str] = None
    chuva_mm: Optional[float] = None
    producao_kg: Optional[float] = None
    observacoes: Optional[str] = None
    # Campos opcionais para controle interno (privado)
    trabalhadores: Optional[str] = None
    avaliacao_interna: Optional[str] = None
    use_internal_evaluation: Optional[bool] = None

# Subscription Plans Models
class SubscriptionPlan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # "Básico", "Profissional", "Premium"
    price_monthly: float
    price_yearly: float  # Desconto anual
    features: List[str]
    limits: dict  # {"properties": 1, "featured_listings": 0, "api_calls": 100}
    active: bool = True
    
class UserSubscription(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    plan_id: str
    status: str  # "active", "canceled", "expired", "trial"
    started_at: datetime
    expires_at: datetime
    auto_renew: bool = True
    payment_method: str = "pix"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Safe Analytics Models (No Transaction Responsibility)
class MarketplaceContact(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    item_id: str
    seller_id: str
    contact_type: str  # "phone", "email", "whatsapp"
    contacted_at: datetime
    contacted_by_region: str = "unknown"

class MarketplaceBoost(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    item_id: str
    user_id: str
    boost_type: str  # "top_listing", "urgent_badge", etc.
    price_paid: float
    duration_days: int
    started_at: datetime
    expires_at: datetime
    payment_id: Optional[str] = None

# Referral System Models  
class ReferralCode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    code: str  # Código único
    uses: int = 0
    max_uses: int = 100
    reward_type: str = "credits"  # credits, discount, premium_days
    reward_amount: float = 50.0  # R$ 50 de crédito
    active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCredits(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    balance: float = 0.0
    earned_total: float = 0.0
    spent_total: float = 0.0
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
# Subscription System Endpoints
@api_router.get("/subscription-plans")
async def get_subscription_plans(user_type: Optional[str] = None):
    """Get available subscription plans based on user type"""
    
    # Planos para PROFISSIONAIS (Trabalhadores) - Mais acessíveis
    professional_plans = [
        {
            "id": "prof_free",
            "name": "Gratuito",
            "user_type": "professional",
            "price_monthly": 0.0,
            "price_yearly": 0.0,
            "features": [
                "Acesso completo ao calendário de sangria",
                "Busca ilimitada de trabalhos",
                "Perfil profissional básico",
                "Suporte por email"
            ],
            "limits": {
                "properties": -1,  # ilimitado para trabalhadores
                "job_applications": -1,
                "calendar_access": True,
                "profile_basic": True
            },
            "active": True,
            "recommended": True,
            "description": "Ideal para profissionais iniciantes"
        },
        {
            "id": "prof_premium",
            "name": "Premium Trabalhador",
            "user_type": "professional", 
            "price_monthly": 9.90,
            "price_yearly": 99.90,  # 2 meses grátis
            "features": [
                "Tudo do plano gratuito",
                "Notificações prioritárias",
                "Estatísticas avançadas de trabalho",
                "Badge de profissional premium",
                "Suporte prioritário"
            ],
            "limits": {
                "properties": -1,
                "job_applications": -1,
                "calendar_access": True,
                "priority_notifications": True,
                "advanced_stats": True
            },
            "active": True,
            "recommended": False,
            "description": "Para profissionais que querem se destacar"
        }
    ]
    
    # Planos para PROPRIETÁRIOS - Melhores recursos
    employer_plans = [
        {
            "id": "emp_basic",
            "name": "Básico Gratuito",
            "user_type": "employer",
            "price_monthly": 0.0,
            "price_yearly": 0.0,
            "features": [
                "2 vagas por mês",
                "Perfil básico da empresa",
                "Calendário para 1 propriedade",
                "5 anúncios no marketplace"
            ],
            "limits": {
                "properties": 1,
                "job_postings_month": 2,
                "featured_listings": 0,
                "marketplace_items": 5
            },
            "active": True,
            "recommended": False,
            "description": "Teste gratuito para proprietários"
        },
        {
            "id": "emp_professional",
            "name": "Profissional",
            "user_type": "employer",
            "price_monthly": 29.90,
            "price_yearly": 299.90,  # economia de 16%
            "features": [
                "10 vagas por mês",
                "Marketplace básico",
                "Calendário para 3 propriedades",
                "20 anúncios no marketplace",
                "2 destaques grátis/mês",
                "Relatórios básicos",
                "🏆 Filtros por conquistas básicas",
                "📊 Avaliações dos profissionais"
            ],
            "limits": {
                "properties": 3,
                "job_postings_month": 10,
                "featured_listings": 2,
                "marketplace_items": 20
            },
            "active": True,
            "recommended": True,
            "description": "Para proprietários pequenos e médios"
        },
        {
            "id": "emp_premium",
            "name": "Premium",
            "user_type": "employer",
            "price_monthly": 59.90,
            "price_yearly": 599.90,  # economia de 16%
            "features": [
                "Vagas ilimitadas",
                "Marketplace premium",
                "Propriedades ilimitadas",
                "Anúncios ilimitados",
                "5 destaques grátis/mês",
                "Relatórios com IA",
                "Suporte prioritário",
                "💎 Banco de Talentos Premium",
                "🔍 Filtros avançados por conquistas",
                "📈 Estatísticas detalhadas dos profissionais",
                "⭐ Ranking inteligente por performance"
            ],
            "limits": {
                "properties": -1,
                "job_postings_month": -1,
                "featured_listings": 5,
                "marketplace_items": -1,
                "ai_reports": True
            },
            "active": True,
            "recommended": False,
            "description": "Para grandes proprietários e empresas"
        },
        {
            "id": "emp_enterprise",
            "name": "Empresarial",
            "user_type": "employer",
            "price_monthly": 149.90,
            "price_yearly": 1499.90,  # economia de 16%
            "features": [
                "Tudo do plano Premium",
                "Multi-usuário (até 10 usuários)",
                "Dashboard administrativo",
                "API personalizada",
                "Suporte 24/7",
                "Consultoria especializada",
                "Treinamentos personalizados",
                "🤖 IA de Seleção de Profissionais",
                "📊 Histórico completo de performance",
                "🎯 Matching automático por especialização"
            ],
            "limits": {
                "properties": -1,
                "job_postings_month": -1,
                "featured_listings": 10,
                "marketplace_items": -1,
                "multi_user": 10,
                "admin_dashboard": True,
                "api_access": True
            },
            "active": True,
            "recommended": False,
            "description": "Para grandes empresas do agronegócio"
        }
    ]
    
    # Return plans based on user type
    if user_type == "professional":
        return professional_plans
    elif user_type == "employer":
        return employer_plans
    else:
        # Return all plans if no user type specified
        return {
            "professional_plans": professional_plans,
            "employer_plans": employer_plans
        }

@api_router.post("/subscribe/{plan_id}")
async def create_subscription(plan_id: str, billing_cycle: str = "monthly", current_user_id: str = Depends(get_current_user)):
    """Create subscription for user"""
    # Get user info to determine user type
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_type = user_doc.get("user_type")
    
    # Get plan details based on user type
    all_plans = await get_subscription_plans()
    
    if user_type == "professional":
        plans = all_plans if isinstance(all_plans, list) else all_plans.get("professional_plans", [])
    elif user_type == "employer":
        plans = all_plans if isinstance(all_plans, list) else all_plans.get("employer_plans", [])
    else:
        # Fallback - get all plans and search
        if isinstance(all_plans, dict):
            plans = all_plans.get("professional_plans", []) + all_plans.get("employer_plans", [])
        else:
            plans = all_plans
    
    plan = next((p for p in plans if p["id"] == plan_id), None)
    
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # Check if plan is for correct user type
    if plan.get("user_type") and plan["user_type"] != user_type:
        raise HTTPException(status_code=403, detail=f"This plan is only available for {plan['user_type']}s")
    
    # Deactivate any existing subscription
    await db.user_subscriptions.update_many(
        {"user_id": current_user_id, "status": "active"},
        {"$set": {"status": "replaced", "auto_renew": False}}
    )
    
    # Calculate price based on billing cycle
    if billing_cycle == "yearly" and plan["price_yearly"] > 0:
        price = plan["price_yearly"]
        duration_days = 365
        discount_message = f"Economia anual: R$ {(plan['price_monthly'] * 12 - plan['price_yearly']):.2f}"
    else:
        price = plan["price_monthly"]
        duration_days = 30
        discount_message = None
    
    if price == 0:
        # Free plan - activate immediately
        subscription = UserSubscription(
            user_id=current_user_id,
            plan_id=plan_id,
            status="active",
            started_at=datetime.now(timezone.utc),
            expires_at=datetime.now(timezone.utc) + timedelta(days=365*10),  # 10 years for free
            auto_renew=False,
            payment_method="free"
        )
        
        await db.user_subscriptions.insert_one(subscription.dict())
        return {
            "message": "Plano gratuito ativado com sucesso!",
            "subscription": subscription,
            "plan": plan
        }
    
    else:
        # Paid plan - return information for PIX payment creation
        return {
            "message": "Plano selecionado - prossiga para pagamento",
            "plan": plan,
            "price": price,
            "billing_cycle": billing_cycle,
            "duration_days": duration_days,
            "discount_message": discount_message,
            "requires_payment": True,
            "payment_amount": price
        }

@api_router.get("/my-subscription")
async def get_user_subscription(current_user_id: str = Depends(get_current_user)):
    """Get current user subscription"""
    # Get user info to determine user type
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_type = user_doc.get("user_type")
    
    subscription = await db.user_subscriptions.find_one({
        "user_id": current_user_id,
        "status": "active"
    })
    
    if not subscription:
        # Return default free plan based on user type
        if user_type == "professional":
            return {
                "plan_id": "prof_free",
                "plan_name": "Gratuito",
                "user_type": "professional",
                "status": "active", 
                "expires_at": None,
                "limits": {
                    "properties": -1,
                    "job_applications": -1,
                    "calendar_access": True,
                    "profile_basic": True
                },
                "is_free": True
            }
        else:  # employer
            return {
                "plan_id": "emp_basic",
                "plan_name": "Básico Gratuito",
                "user_type": "employer",
                "status": "active", 
                "expires_at": None,
                "limits": {
                    "properties": 1,
                    "job_postings_month": 2,
                    "featured_listings": 0,
                    "marketplace_items": 5
                },
                "is_free": True
            }
    
    # Get plan details
    all_plans = await get_subscription_plans(user_type)
    plan_details = next((p for p in all_plans if p["id"] == subscription["plan_id"]), None)
    
    result = UserSubscription(**subscription).dict()
    if plan_details:
        result["plan_details"] = plan_details
        result["limits"] = plan_details.get("limits", {})
    
    return result

# Safe Marketplace Analytics (No Transaction Responsibility)
@api_router.post("/marketplace/{item_id}/contact-made")
async def record_contact_made(
    item_id: str,
    contact_data: dict,
    current_user_id: str = Depends(get_current_user)
):
    """Record when someone contacts seller (for analytics only)"""
    # Find the item
    item = await db.marketplace_items.find_one({"id": item_id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Record contact (analytics only - no money involved)
    contact_record = {
        "id": str(uuid.uuid4()),
        "item_id": item_id,
        "seller_id": item["seller_id"],
        "contact_type": contact_data.get("type", "phone"),  # phone, email, whatsapp
        "contacted_at": datetime.now(timezone.utc),
        "contacted_by_region": contact_data.get("region", "unknown")
    }
    
    await db.marketplace_contacts.insert_one(contact_record)
    
    # Update item analytics
    await db.marketplace_items.update_one(
        {"id": item_id},
        {"$inc": {"contact_count": 1, "views": 1}}
    )
    
    return {
        "message": "Contato registrado para estatísticas",
        "disclaimer": "HeveaTalent facilita o contato, mas não participa da transação"
    }

# Marketplace Boost Products (Safe Revenue Model)
@api_router.post("/marketplace/{item_id}/boost")
async def boost_marketplace_item(
    item_id: str,
    boost_data: dict,
    current_user_id: str = Depends(get_current_user)
):
    """Boost marketplace item visibility (paid feature)"""
    # Verify item belongs to user
    item = await db.marketplace_items.find_one({"id": item_id, "seller_id": current_user_id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found or not authorized")
    
    boost_type = boost_data.get("type", "top_listing")
    boost_duration = boost_data.get("duration", 7)  # days
    
    # Boost pricing
    boost_prices = {
        "top_listing": 19.90,      # 7 days on top
        "urgent_badge": 9.90,      # 3 days urgent badge  
        "auto_refresh": 4.90,      # Daily auto refresh
        "premium_photos": 14.90,   # Up to 10 photos
        "video_support": 9.90,     # Video in listing
        "whatsapp_direct": 7.90    # Direct WhatsApp button
    }
    
    price = boost_prices.get(boost_type, 19.90)
    
    # Create PIX payment for boost (similar to featured listings)
    boost_payment = {
        "item_id": f"boost_{item_id}",
        "amount": price,
        "type": boost_type,
        "duration": boost_duration,
        "description": f"Boost: {boost_type} por {boost_duration} dias"
    }
    
    return {
        "message": "Boost disponível via PIX",
        "price": price,
        "type": boost_type,
        "duration": boost_duration,
        "disclaimer": "Serviço de publicidade - não há intermediação de vendas"
    }

# Subscription Plan Validation
@api_router.get("/check-plan-limits/{action}")
async def check_plan_limits(action: str, current_user_id: str = Depends(get_current_user)):
    """Check if user can perform action based on their plan limits"""
    user_subscription = await get_user_subscription(current_user_id)
    limits = user_subscription.get("limits", {})
    
    # Get current usage
    current_usage = {}
    
    if action == "create_property":
        if limits.get("properties", 0) == -1:
            return {"allowed": True, "message": "Propriedades ilimitadas"}
        
        current_properties = await db.bleeding_properties.count_documents({
            "owner_id": current_user_id,
            "is_active": True
        })
        
        if current_properties >= limits.get("properties", 1):
            return {
                "allowed": False,
                "message": f"Limite de {limits['properties']} propriedades atingido. Considere fazer upgrade do plano.",
                "current": current_properties,
                "limit": limits["properties"]
            }
        
        return {
            "allowed": True,
            "message": f"Você pode criar mais {limits['properties'] - current_properties} propriedades",
            "current": current_properties,
            "limit": limits["properties"]
        }
    
    elif action == "create_job":
        if limits.get("job_postings_month", 0) == -1:
            return {"allowed": True, "message": "Vagas ilimitadas"}
        
        # Count jobs posted this month
        start_of_month = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        current_jobs = await db.job_postings.count_documents({
            "employer_id": current_user_id,
            "created_at": {"$gte": start_of_month}
        })
        
        if current_jobs >= limits.get("job_postings_month", 2):
            return {
                "allowed": False,
                "message": f"Limite de {limits['job_postings_month']} vagas por mês atingido. Considere fazer upgrade do plano.",
                "current": current_jobs,
                "limit": limits["job_postings_month"]
            }
        
        return {
            "allowed": True,
            "message": f"Você pode criar mais {limits['job_postings_month'] - current_jobs} vagas este mês",
            "current": current_jobs,
            "limit": limits["job_postings_month"]
        }
    
    elif action == "create_marketplace_item":
        if limits.get("marketplace_items", 0) == -1:
            return {"allowed": True, "message": "Anúncios ilimitados"}
        
        current_items = await db.marketplace_items.count_documents({
            "seller_id": current_user_id,
            "is_active": True
        })
        
        if current_items >= limits.get("marketplace_items", 5):
            return {
                "allowed": False,
                "message": f"Limite de {limits['marketplace_items']} anúncios atingido. Considere fazer upgrade do plano.",
                "current": current_items,
                "limit": limits["marketplace_items"]
            }
        
        return {
            "allowed": True,
            "message": f"Você pode criar mais {limits['marketplace_items'] - current_items} anúncios",
            "current": current_items,
            "limit": limits["marketplace_items"]
        }
    
    return {"allowed": True, "message": "Ação permitida"}

# Credits and Referral System
@api_router.get("/my-credits")
async def get_user_credits(current_user_id: str = Depends(get_current_user)):
    """Get user credits balance"""
    credits = await db.user_credits.find_one({"user_id": current_user_id})
    
    if not credits:
        # Create initial credits record
        credits = UserCredits(user_id=current_user_id, balance=0.0)
        await db.user_credits.insert_one(credits.dict())
        return credits
    
    return UserCredits(**credits)

@api_router.post("/referral-code")
async def create_referral_code(current_user_id: str = Depends(get_current_user)):
    """Create referral code for user"""
    # Check if user already has a code
    existing = await db.referral_codes.find_one({"user_id": current_user_id, "active": True})
    if existing:
        return ReferralCode(**existing)
    
    # Generate unique code
    import random
    import string
    
    user = await db.users.find_one({"id": current_user_id})
    user_name = user.get("name", "USER").replace(" ", "").upper()[:6]
    random_part = ''.join(random.choices(string.digits, k=4))
    code = f"HEVEA{user_name}{random_part}"
    
    # Create referral code
    referral = ReferralCode(
        user_id=current_user_id,
        code=code,
        reward_amount=50.0  # R$ 50 credit for each referral
    )
    
    await db.referral_codes.insert_one(referral.dict())
    return referral

@api_router.post("/use-referral/{code}")
async def use_referral_code(code: str, current_user_id: str = Depends(get_current_user)):
    """Use referral code to get credits"""
    # Find referral code
    referral = await db.referral_codes.find_one({"code": code, "active": True})
    if not referral:
        raise HTTPException(status_code=404, detail="Código de referência inválido")
    
    if referral["uses"] >= referral["max_uses"]:
        raise HTTPException(status_code=400, detail="Código esgotado")
    
    # Check if user already used this code
    # (Implementation to prevent multiple uses by same user)
    
    # Add credits to both users
    reward_amount = referral["reward_amount"]
    
    # Credits for referrer
    await db.user_credits.update_one(
        {"user_id": referral["user_id"]},
        {
            "$inc": {"balance": reward_amount, "earned_total": reward_amount},
            "$set": {"last_updated": datetime.now(timezone.utc)}
        },
        upsert=True
    )
    
    # Credits for referee  
    await db.user_credits.update_one(
        {"user_id": current_user_id},
        {
            "$inc": {"balance": reward_amount, "earned_total": reward_amount},
            "$set": {"last_updated": datetime.now(timezone.utc)}
        },
        upsert=True
    )
    
    # Update referral usage
    await db.referral_codes.update_one(
        {"code": code},
        {"$inc": {"uses": 1}}
    )
    
    return {
        "message": f"Código aplicado! Você e o indicador receberam R$ {reward_amount} em créditos",
        "credits_earned": reward_amount
    }

# PIX Payment Models
class PixPaymentCreate(BaseModel):
    item_id: str
    amount: float = 39.90  # Fixed price for featured listing
    customer_name: str
    customer_email: str
    customer_document: str  # CPF or CNPJ
    days: int = 15  # Featured duration

class PixPayment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    item_id: str
    amount: float
    currency: str = "BRL"
    status: str = "pending"  # pending, paid, expired, failed
    payment_method: str = "pix"
    pix_qr_code: Optional[str] = None
    pix_qr_code_base64: Optional[str] = None
    pix_code: Optional[str] = None
    external_payment_id: Optional[str] = None
    expires_at: datetime
    paid_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    customer_info: dict = {}
    webhook_events: List[dict] = []

class PixPaymentResponse(BaseModel):
    payment_id: str
    status: str
    amount: float
    currency: str
    qr_code: str
    qr_code_base64: str
    pix_code: str
    expires_at: datetime
    payment_url: Optional[str] = None

class PixWebhookEvent(BaseModel):
    event_type: str
    payment_id: str
    status: str
    external_payment_id: str
    paid_at: Optional[datetime] = None
    amount: Optional[float] = None 

# PIX Payment Provider (PagBrasil simulation for development)
class PixPaymentProvider:
    def __init__(self):
        self.api_key = os.environ.get('PAGBRASIL_API_KEY', 'sandbox_test_key')
        self.secret_key = os.environ.get('PAGBRASIL_SECRET_KEY', 'sandbox_secret_key')
        self.webhook_secret = os.environ.get('PAGBRASIL_WEBHOOK_SECRET', 'webhook_secret')
        self.sandbox_mode = os.environ.get('PIX_SANDBOX_MODE', 'true').lower() == 'true'
        self.base_url = "https://sandbox.pagbrasil.com/api/v1" if self.sandbox_mode else "https://api.pagbrasil.com/v1"
    
    def create_payment(self, payment_data: PixPaymentCreate, user_id: str) -> dict:
        """Create PIX payment - simulated for development"""
        if self.sandbox_mode:
            # Simulate PagBrasil response for development
            payment_id = str(uuid.uuid4())
            
            # Generate realistic PIX QR code content
            pix_code = f"00020126580014br.gov.bcb.pix0136{payment_id}52040000530398654{payment_data.amount:.2f}5802BR5915HEVEA TALENT6009SAO PAULO62070503***6304"
            
            # Simulate base64 QR code image
            import base64
            qr_code_base64 = base64.b64encode(f"QR_CODE_IMAGE_DATA_{payment_id}".encode()).decode()
            
            return {
                "success": True,
                "payment_id": payment_id,
                "external_payment_id": f"pagbrasil_{payment_id}",
                "status": "pending",
                "amount": payment_data.amount,
                "currency": "BRL",
                "pix_code": pix_code,
                "qr_code": pix_code,
                "qr_code_base64": qr_code_base64,
                "expires_at": datetime.now(timezone.utc) + timedelta(minutes=30),
                "payment_url": f"https://checkout.pagbrasil.com/pix/{payment_id}"
            }
        else:
            # Real PagBrasil API integration would go here
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "amount": payment_data.amount,
                "currency": "BRL",
                "payment_method": "pix",
                "customer": {
                    "name": payment_data.customer_name,
                    "email": payment_data.customer_email,
                    "document": payment_data.customer_document
                },
                "order": {
                    "reference": payment_data.item_id,
                    "description": f"Featured Listing - {payment_data.days} days"
                }
            }
            
            try:
                response = requests.post(f"{self.base_url}/payments", 
                                       json=payload, headers=headers, timeout=10)
                return response.json()
            except Exception as e:
                return {"success": False, "error": str(e)}
    
    def verify_webhook_signature(self, payload: str, signature: str, timestamp: str) -> bool:
        """Verify webhook signature for security"""
        if self.sandbox_mode:
            # In sandbox mode, accept any signature for development
            return True
        
        # Real signature verification for production
        expected_signature = hmac.new(
            self.webhook_secret.encode(),
            f"{timestamp}.{payload}".encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={expected_signature}", signature)
    
    def get_payment_status(self, external_payment_id: str) -> dict:
        """Get payment status from provider"""
        if self.sandbox_mode:
            # Simulate payment status check
            return {
                "success": True,
                "status": "pending",
                "external_payment_id": external_payment_id
            }
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            response = requests.get(f"{self.base_url}/payments/{external_payment_id}", 
                                  headers=headers, timeout=10)
            return response.json()
        except Exception as e:
            return {"success": False, "error": str(e)}

# Initialize PIX provider
pix_provider = PixPaymentProvider()

@api_router.post("/rate-professional")
async def rate_professional(professional_id: str, rating: int, current_user_id: str = Depends(get_current_user)):
    # Only employers can rate
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'employer':
        raise HTTPException(status_code=403, detail="Only employers can rate professionals")
    
    if rating < 1 or rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    # Store rating (for analytics)
    rating_data = {
        "id": str(uuid.uuid4()),
        "professional_id": professional_id,
        "employer_id": current_user_id,
        "rating": rating,
        "created_at": datetime.now(timezone.utc)
    }
    await db.ratings.insert_one(rating_data)
    
    # Update professional stats (background analytics)
    professional_doc = await db.users.find_one({"id": professional_id})
    if professional_doc:
        # Calculate new achievements
        ratings_count = await db.ratings.count_documents({"professional_id": professional_id})
        avg_rating = await db.ratings.aggregate([
            {"$match": {"professional_id": professional_id}},
            {"$group": {"_id": None, "avg": {"$avg": "$rating"}}}
        ]).to_list(1)
        
        achievements = professional_doc.get('achievements', ['welcome'])
        new_achievements = set(achievements)
        
        # Enhanced achievement logic for heveicultura
        current_avg = avg_rating[0]['avg'] if avg_rating else 0
        
        # Basic achievements
        if ratings_count >= 1 and 'first_rating' not in achievements:
            new_achievements.add('first_rating')
        if ratings_count >= 5 and 'active_professional' not in achievements:
            new_achievements.add('active_professional')
        if current_avg >= 4.5 and 'high_rated' not in achievements:
            new_achievements.add('high_rated')
            
        # Premium achievements (for filtering)
        if ratings_count >= 10 and current_avg >= 4.0 and 'experienced_pro' not in achievements:
            new_achievements.add('experienced_pro')
        if ratings_count >= 20 and current_avg >= 4.5 and 'top_professional' not in achievements:
            new_achievements.add('top_professional')
        if ratings_count >= 50 and current_avg >= 4.7 and 'master_sangrador' not in achievements:
            new_achievements.add('master_sangrador')
            
        # Specialized achievements
        specialization = professional_doc.get('specialization', '')
        if specialization == 'sangrador' and current_avg >= 4.5 and ratings_count >= 10 and 'expert_sangrador' not in achievements:
            new_achievements.add('expert_sangrador')
        if specialization == 'gerente' and current_avg >= 4.3 and ratings_count >= 5 and 'farm_manager' not in achievements:
            new_achievements.add('farm_manager')
        if specialization == 'agronomo' and current_avg >= 4.2 and ratings_count >= 3 and 'certified_agronomist' not in achievements:
            new_achievements.add('certified_agronomist')
        
        # Update stats (for employer analytics)
        stats = {
            "total_ratings": ratings_count,
            "average_rating": avg_rating[0]['avg'] if avg_rating else 0,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
        await db.users.update_one(
            {"id": professional_id},
            {"$set": {"achievements": list(new_achievements), "stats": stats}}
        )
    
    return {"message": "Rating recorded successfully"}

@api_router.get("/professional-stats/{professional_id}")
async def get_professional_stats(professional_id: str, current_user_id: str = Depends(get_current_user)):
    # Only employers can see detailed stats
    user_doc = await db.users.find_one({"id": current_user_id})
    if not user_doc or user_doc['user_type'] != 'employer':
        raise HTTPException(status_code=403, detail="Only employers can view detailed stats")
    
    professional_doc = await db.users.find_one({"id": professional_id})
    if not professional_doc:
        raise HTTPException(status_code=404, detail="Professional not found")
    
    return {
        "name": professional_doc['name'],
        "achievements": professional_doc.get('achievements', []),
        "stats": professional_doc.get('stats', {}),
        "experience_years": professional_doc.get('experience_years'),
        "specialization": professional_doc.get('specialization')
    }

@api_router.get("/professionals")
async def search_professionals(
    specialization: Optional[str] = None,
    min_rating: Optional[float] = None,
    achievement_filter: Optional[str] = None,
    current_user_id: str = Depends(get_current_user)
):
    """Search professionals with advanced filters (premium feature)"""
    # Check user plan for filtering access
    user_subscription = await get_user_subscription(current_user_id)
    plan_id = user_subscription.get("plan_id", "emp_basic")
    
    # Build query
    query = {"user_type": "professional"}
    
    if specialization:
        query["specialization"] = specialization
    
    # Get all professionals first
    professionals = await db.users.find(query).to_list(100)
    
    # Filter by achievements and rating (premium feature)
    filtered_professionals = []
    
    for prof in professionals:
        prof_stats = prof.get('stats', {})
        prof_achievements = prof.get('achievements', [])
        avg_rating = prof_stats.get('average_rating', 0)
        
        # Apply rating filter
        if min_rating and avg_rating < min_rating:
            continue
            
        # Apply achievement filter (premium feature)
        if achievement_filter:
            # Check if user has premium access to filters
            if plan_id in ['emp_basic'] and achievement_filter != 'all':
                # Basic users can only see all professionals
                pass
            elif plan_id in ['emp_professional'] and achievement_filter in ['top_professional', 'master_sangrador']:
                # Professional plan can't access top tier filters
                continue
            elif achievement_filter != 'all' and achievement_filter not in prof_achievements:
                continue
        
        # Prepare response data
        professional_data = {
            "id": prof["id"],
            "name": prof["name"],
            "specialization": prof.get("specialization", ""),
            "experience_years": prof.get("experience_years", 0),
            "achievements": prof_achievements,
            "stats": prof_stats,
            "phone": prof.get("phone", ""),
            "created_at": prof.get("created_at")
        }
        
        # Add premium data based on plan
        if plan_id in ['emp_premium', 'emp_enterprise']:
            # Premium users get full access to ratings and detailed stats
            professional_data["average_rating"] = avg_rating
            professional_data["total_ratings"] = prof_stats.get('total_ratings', 0)
        elif plan_id == 'emp_professional':
            # Professional users get basic ratings
            professional_data["average_rating"] = avg_rating if avg_rating > 0 else None
        
        filtered_professionals.append(professional_data)
    
    # Sort by rating (premium feature)
    if plan_id in ['emp_premium', 'emp_enterprise'] and min_rating:
        filtered_professionals.sort(key=lambda x: x.get('average_rating', 0), reverse=True)
    
    return {
        "professionals": filtered_professionals,
        "total": len(filtered_professionals),
        "filters_available": {
            "rating_filter": plan_id in ['emp_professional', 'emp_premium', 'emp_enterprise'],
            "achievement_filter": plan_id in ['emp_premium', 'emp_enterprise'],
            "detailed_stats": plan_id in ['emp_premium', 'emp_enterprise']
        },
        "plan_info": {
            "current_plan": plan_id,
            "upgrade_message": "Upgrade para Premium para acesso completo ao Banco de Talentos" if plan_id == 'emp_basic' else None
        }
    }

@api_router.get("/achievements/definitions")
async def get_achievement_definitions():
    """Get all available achievements and their meanings"""
    return {
        "achievements": {
            "welcome": {
                "name": "Bem-vindo",
                "description": "Cadastrou-se na plataforma",
                "icon": "🤝",
                "tier": "basic"
            },
            "first_rating": {
                "name": "Primeira Avaliação",
                "description": "Recebeu sua primeira avaliação",
                "icon": "⭐",
                "tier": "basic"
            },
            "active_professional": {
                "name": "Profissional Ativo",
                "description": "5+ avaliações recebidas",
                "icon": "🏆",
                "tier": "bronze"
            },
            "high_rated": {
                "name": "Bem Avaliado",
                "description": "Média de 4.5+ estrelas",
                "icon": "🌟",
                "tier": "silver"
            },
            "experienced_pro": {
                "name": "Profissional Experiente",
                "description": "10+ avaliações com média 4.0+",
                "icon": "💼",
                "tier": "gold"
            },
            "top_professional": {
                "name": "Profissional Destaque",
                "description": "20+ avaliações com média 4.5+",
                "icon": "👑",
                "tier": "platinum"
            },
            "master_sangrador": {
                "name": "Mestre Sangrador",
                "description": "50+ avaliações com média 4.7+",
                "icon": "🔥",
                "tier": "diamond"
            },
            "expert_sangrador": {
                "name": "Sangrador Especialista",
                "description": "Especialista em sangria com alta avaliação",
                "icon": "🔪",
                "tier": "specialist"
            },
            "farm_manager": {
                "name": "Gerente de Campo",
                "description": "Gerente experiente com boas avaliações",
                "icon": "📋",
                "tier": "specialist"
            },
            "certified_agronomist": {
                "name": "Agrônomo Certificado",
                "description": "Engenheiro Agrônomo com comprovação",
                "icon": "🎓",
                "tier": "specialist"
            }
        },
        "tiers": {
            "basic": {"color": "#6B7280", "level": 1},
            "bronze": {"color": "#CD7F32", "level": 2},
            "silver": {"color": "#C0C0C0", "level": 3},
            "gold": {"color": "#FFD700", "level": 4},
            "platinum": {"color": "#E5E4E2", "level": 5},
            "diamond": {"color": "#B9F2FF", "level": 6},
            "specialist": {"color": "#8B5CF6", "level": 7}
        }
    }

# Bleeding Calendar Endpoints
@api_router.post("/bleeding-properties", response_model=BleedingProperty)
async def create_bleeding_property(property_data: BleedingPropertyCreate, current_user_id: str = Depends(get_current_user)):
    property_obj = BleedingProperty(**property_data.dict(), owner_id=current_user_id)
    await db.bleeding_properties.insert_one(property_obj.dict())
    return property_obj

@api_router.get("/bleeding-properties", response_model=List[BleedingProperty])
async def get_bleeding_properties(current_user_id: str = Depends(get_current_user)):
    properties = await db.bleeding_properties.find({"owner_id": current_user_id, "is_active": True}).to_list(100)
    return [BleedingProperty(**prop) for prop in properties]

@api_router.post("/bleeding-records", response_model=BleedingDayRecord)
async def create_bleeding_record(record_data: BleedingDayRecordCreate, current_user_id: str = Depends(get_current_user)):
    # Verify property belongs to user
    property_doc = await db.bleeding_properties.find_one({"id": record_data.property_id, "owner_id": current_user_id})
    if not property_doc:
        raise HTTPException(status_code=404, detail="Property not found or not authorized")
    
    # Check if record already exists for this date
    existing_record = await db.bleeding_records.find_one({
        "property_id": record_data.property_id,
        "date": record_data.date
    })
    
    if existing_record:
        raise HTTPException(status_code=400, detail="Record already exists for this date")
    
    record = BleedingDayRecord(**record_data.dict(), user_id=current_user_id)
    await db.bleeding_records.insert_one(record.dict())
    return record

@api_router.put("/bleeding-records/{record_id}", response_model=BleedingDayRecord)
async def update_bleeding_record(record_id: str, record_data: BleedingDayRecordUpdate, current_user_id: str = Depends(get_current_user)):
    # Find existing record
    existing_record = await db.bleeding_records.find_one({"id": record_id, "user_id": current_user_id})
    if not existing_record:
        raise HTTPException(status_code=404, detail="Record not found or not authorized")
    
    # Update record data
    update_data = record_data.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    await db.bleeding_records.update_one(
        {"id": record_id},
        {"$set": update_data}
    )
    
    # Return updated record
    updated_record = await db.bleeding_records.find_one({"id": record_id})
    return BleedingDayRecord(**updated_record)

@api_router.get("/bleeding-records/{property_id}")
async def get_bleeding_records(property_id: str, month: Optional[str] = None, current_user_id: str = Depends(get_current_user)):
    # Verify property belongs to user
    property_doc = await db.bleeding_properties.find_one({"id": property_id, "owner_id": current_user_id})
    if not property_doc:
        raise HTTPException(status_code=404, detail="Property not found or not authorized")
    
    query = {"property_id": property_id}
    if month:  # Format: YYYY-MM
        query["date"] = {"$regex": f"^{month}"}
    
    activities = await db.bleeding_records.find(query).to_list(1000)
    return [BleedingDayRecord(**activity) for activity in activities]

@api_router.get("/bleeding-records/{property_id}/summary")
async def get_bleeding_summary(property_id: str, month: str, current_user_id: str = Depends(get_current_user)):
    # Verify property belongs to user
    property_doc = await db.bleeding_properties.find_one({"id": property_id, "owner_id": current_user_id})
    if not property_doc:
        raise HTTPException(status_code=404, detail="Property not found or not authorized")
    
    # Calculate intelligent monthly summations
    pipeline = [
        {"$match": {"property_id": property_id, "date": {"$regex": f"^{month}"}}},
        {"$group": {
            "_id": None,
            "total_chuva_mm": {"$sum": "$chuva_mm"},
            "total_producao_kg": {"$sum": "$producao_kg"},
            "total_sangria_dias": {"$sum": {"$cond": ["$sangria", 1, 0]}},
            "total_reposicao": {"$sum": "$reposicao"},
            "total_sangria_perdida": {"$sum": "$sangria_perdida"},
            "total_fungicida_aplicacoes": {"$sum": {"$cond": ["$fungicida", 1, 0]}},
            "total_ethrel_aplicacoes": {"$sum": {"$cond": ["$ethrel", 1, 0]}},
            "total_records": {"$sum": 1}
        }}
    ]
    
    result = await db.bleeding_records.aggregate(pipeline).to_list(1)
    
    if result:
        summary_data = result[0]
        # Remove the MongoDB _id field
        summary_data.pop("_id", None)
    else:
        summary_data = {
            "total_chuva_mm": 0,
            "total_producao_kg": 0,
            "total_sangria_dias": 0,
            "total_reposicao": 0,
            "total_sangria_perdida": 0,
            "total_fungicida_aplicacoes": 0,
            "total_ethrel_aplicacoes": 0,
            "total_records": 0
        }
    
    return {
        "month": month,
        "property": BleedingProperty(**property_doc),
        "summary": summary_data
    }

@api_router.delete("/bleeding-records/{record_id}")
async def delete_bleeding_record(record_id: str, current_user_id: str = Depends(get_current_user)):
    result = await db.bleeding_records.delete_one({"id": record_id, "user_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Record not found or not authorized")
    return {"message": "Record deleted successfully"}

# PIX Payment Endpoints
@api_router.post("/marketplace/{item_id}/feature/payment", response_model=PixPaymentResponse)
async def create_feature_payment(
    item_id: str, 
    payment_data: PixPaymentCreate, 
    current_user_id: str = Depends(get_current_user)
):
    # Verify item exists and belongs to user
    item = await db.marketplace_items.find_one({"id": item_id, "seller_id": current_user_id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found or not authorized")
    
    # Check if item is already featured and active
    if item.get('featured', False) and item.get('featured_until'):
        featured_until = item['featured_until']
        if isinstance(featured_until, str):
            featured_until = datetime.fromisoformat(featured_until.replace('Z', '+00:00'))
        
        if featured_until > datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Item is already featured")
    
    try:
        # Create payment with PIX provider
        provider_response = pix_provider.create_payment(payment_data, current_user_id)
        
        if not provider_response.get("success"):
            raise HTTPException(status_code=400, detail=f"Payment creation failed: {provider_response.get('error', 'Unknown error')}")
        
        # Save payment record
        payment = PixPayment(
            user_id=current_user_id,
            item_id=item_id,
            amount=payment_data.amount,
            status="pending",
            pix_qr_code=provider_response.get("pix_code"),
            pix_qr_code_base64=provider_response.get("qr_code_base64"),
            pix_code=provider_response.get("pix_code"),
            external_payment_id=provider_response.get("external_payment_id"),
            expires_at=provider_response.get("expires_at"),
            customer_info={
                "name": payment_data.customer_name,
                "email": payment_data.customer_email,
                "document": payment_data.customer_document,
                "days": payment_data.days
            }
        )
        
        await db.pix_payments.insert_one(payment.dict())
        
        return PixPaymentResponse(
            payment_id=payment.id,
            status=payment.status,
            amount=payment.amount,
            currency=payment.currency,
            qr_code=payment.pix_qr_code,
            qr_code_base64=payment.pix_qr_code_base64,
            pix_code=payment.pix_code,
            expires_at=payment.expires_at,
            payment_url=provider_response.get("payment_url")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@api_router.get("/marketplace/payments/{payment_id}")
async def get_payment_status(payment_id: str, current_user_id: str = Depends(get_current_user)):
    # Find payment record
    payment = await db.pix_payments.find_one({"id": payment_id, "user_id": current_user_id})
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Check payment status with provider if still pending
    if payment.get("status") == "pending" and payment.get("external_payment_id"):
        provider_status = pix_provider.get_payment_status(payment["external_payment_id"])
        
        if provider_status.get("success") and provider_status.get("status") != payment.get("status"):
            # Update payment status
            await db.pix_payments.update_one(
                {"id": payment_id},
                {"$set": {"status": provider_status.get("status")}}
            )
            payment["status"] = provider_status.get("status")
    
    return {
        "payment_id": payment["id"],
        "status": payment["status"],
        "amount": payment["amount"],
        "currency": payment["currency"],
        "expires_at": payment["expires_at"],
        "paid_at": payment.get("paid_at"),
        "item_id": payment["item_id"]
    }

@api_router.post("/webhooks/pix")
async def pix_webhook(request: Request):
    """Handle PIX payment webhooks from PagBrasil"""
    try:
        # Get raw body and headers
        body = await request.body()
        payload = body.decode('utf-8')
        
        signature = request.headers.get('x-pagbrasil-signature', '')
        timestamp = request.headers.get('x-pagbrasil-timestamp', str(int(datetime.now().timestamp())))
        
        # Verify webhook signature for security
        if not pix_provider.verify_webhook_signature(payload, signature, timestamp):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")
        
        # Parse webhook data
        webhook_data = json.loads(payload)
        
        # Extract payment information
        external_payment_id = webhook_data.get('payment_id')
        status = webhook_data.get('status', 'unknown')
        
        if not external_payment_id:
            raise HTTPException(status_code=400, detail="Missing payment_id in webhook")
        
        # Find payment record
        payment = await db.pix_payments.find_one({"external_payment_id": external_payment_id})
        if not payment:
            # Log unknown payment but return success to avoid retries
            print(f"Webhook received for unknown payment: {external_payment_id}")
            return {"status": "ok", "message": "Payment not found"}
        
        # Update payment status
        update_data = {
            "status": status,
            "$push": {
                "webhook_events": {
                    "timestamp": datetime.now(timezone.utc),
                    "event_type": webhook_data.get('event_type', 'payment_update'),
                    "status": status,
                    "raw_data": webhook_data
                }
            }
        }
        
        # If payment is confirmed, set paid timestamp and activate featured listing
        if status == "paid":
            update_data["paid_at"] = datetime.now(timezone.utc)
            
            # Activate featured listing
            item_id = payment["item_id"]
            days = payment.get("customer_info", {}).get("days", 15)
            featured_until = datetime.now(timezone.utc) + timedelta(days=days)
            
            await db.marketplace_items.update_one(
                {"id": item_id},
                {"$set": {
                    "featured": True,
                    "featured_until": featured_until,
                    "featured_at": datetime.now(timezone.utc)
                }}
            )
        
        # Update payment record
        await db.pix_payments.update_one(
            {"id": payment["id"]},
            update_data
        )
        
        return {"status": "ok", "message": "Webhook processed successfully"}
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in webhook payload")
    except Exception as e:
        print(f"Webhook processing error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal webhook processing error")

@api_router.get("/marketplace/payments")
async def list_user_payments(current_user_id: str = Depends(get_current_user)):
    # Get user's payment history
    payments = await db.pix_payments.find({"user_id": current_user_id}).sort("created_at", -1).to_list(50)
    
    payment_list = []
    for payment in payments:
        # Get associated item info
        item = await db.marketplace_items.find_one({"id": payment["item_id"]})
        
        payment_list.append({
            "payment_id": payment["id"],
            "status": payment["status"],
            "amount": payment["amount"],
            "currency": payment["currency"],
            "created_at": payment["created_at"],
            "paid_at": payment.get("paid_at"),
            "expires_at": payment["expires_at"],
            "item": {
                "id": payment["item_id"],
                "title": item.get("title", "Unknown") if item else "Deleted Item",
                "category": item.get("category", "") if item else ""
            }
        })
    
    return payment_list

# Marketplace Routes
@api_router.post("/marketplace", response_model=MarketplaceItem)
async def create_marketplace_item(item_data: MarketplaceItemCreate, current_user_id: str = Depends(get_current_user)):
    item = MarketplaceItem(**item_data.dict(), seller_id=current_user_id)
    await db.marketplace_items.insert_one(item.dict())
    return item

@api_router.get("/marketplace", response_model=List[MarketplaceItem])
async def get_marketplace_items(category: Optional[str] = None):
    # Clean expired featured items first
    now = datetime.now(timezone.utc)
    await db.marketplace_items.update_many(
        {"featured_until": {"$lt": now}},
        {"$set": {"featured": False, "featured_until": None}}
    )
    
    query = {"is_active": True}
    if category:
        query["category"] = category
    
    # Get items with featured first, then by creation date
    pipeline = [
        {"$match": query},
        {"$sort": {
            "featured": -1,  # Featured items first
            "featured_at": -1,  # Most recent featured first
            "created_at": -1  # Then by creation date
        }},
        {"$limit": 100}
    ]
    
    items = await db.marketplace_items.aggregate(pipeline).to_list(100)
    return [MarketplaceItem(**item) for item in items]

@api_router.get("/my-marketplace", response_model=List[MarketplaceItem])
async def get_my_marketplace_items(current_user_id: str = Depends(get_current_user)):
    items = await db.marketplace_items.find({"seller_id": current_user_id}).to_list(100)
    return [MarketplaceItem(**item) for item in items]

@api_router.delete("/marketplace/{item_id}")
async def delete_marketplace_item(item_id: str, current_user_id: str = Depends(get_current_user)):
    result = await db.marketplace_items.delete_one({"id": item_id, "seller_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found or not authorized")
    return {"message": "Item deleted successfully"}

# Featured Listings - SIMPLE & SECURE
@api_router.post("/marketplace/{item_id}/feature")
async def feature_marketplace_item(item_id: str, current_user_id: str = Depends(get_current_user)):
    # Check if item belongs to user
    item = await db.marketplace_items.find_one({"id": item_id, "seller_id": current_user_id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found or not authorized")
    
    # Check if already featured
    if item.get('featured') and item.get('featured_until'):
        featured_until = item['featured_until']
        if isinstance(featured_until, str):
            featured_until = datetime.fromisoformat(featured_until.replace('Z', '+00:00'))
        if featured_until > datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Item is already featured")
    
    # For now, simulate payment success (in real app, integrate with PIX gateway)
    # In production: generate PIX code, wait for payment confirmation
    
    # Feature for 15 days
    featured_until = datetime.now(timezone.utc) + timedelta(days=15)
    
    await db.marketplace_items.update_one(
        {"id": item_id},
        {"$set": {
            "featured": True,
            "featured_until": featured_until,
            "featured_at": datetime.now(timezone.utc)
        }}
    )
    
    return {
        "message": "Item featured successfully!",
        "featured_until": featured_until,
        "price": 39.90,
        "duration_days": 15
    }

@api_router.get("/marketplace/{item_id}/feature-info")
async def get_feature_info(item_id: str, current_user_id: str = Depends(get_current_user)):
    item = await db.marketplace_items.find_one({"id": item_id, "seller_id": current_user_id})
    if not item:
        raise HTTPException(status_code=404, detail="Item not found or not authorized")
    
    is_featured = item.get('featured', False)
    featured_until = None
    
    if is_featured and item.get('featured_until'):
        featured_until = item['featured_until']
        if isinstance(featured_until, str):
            featured_until = datetime.fromisoformat(featured_until.replace('Z', '+00:00'))
        
        # Check if expired
        if featured_until <= datetime.now(timezone.utc):
            is_featured = False
            featured_until = None
    
    return {
        "is_featured": is_featured,
        "featured_until": featured_until,
        "price": 39.90,
        "duration_days": 15
    }

# Add a root API endpoint for status/health check
@api_router.get("/")
async def api_root():
    """API root endpoint - returns basic API information"""
    return {
        "message": "HeveaTalent API",
        "version": "1.0.0",
        "description": "API para plataforma de conexão de talentos em heveicultura",
        "endpoints": {
            "auth": "/api/auth/*",
            "jobs": "/api/jobs",
            "work-offers": "/api/work-offers", 
            "marketplace": "/api/marketplace",
            "professionals": "/api/professionals",
            "calendar": "/api/bleeding-*",
            "plans": "/api/subscription-plans",
            "payments": "/api/marketplace/*/feature/payment"
        },
        "status": "operational"
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()