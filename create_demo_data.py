#!/usr/bin/env python3
"""
HeveaTalent - Criar dados demo para teste público
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone, timedelta
import bcrypt
import uuid

class DemoDataCreator:
    def __init__(self):
        # Use ambiente local para criar dados
        mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        db_name = os.environ.get('DB_NAME', 'hevea_talent')
        
        self.client = AsyncIOMotorClient(mongo_url)
        self.db = self.client[db_name]
        
    def hash_password(self, password: str) -> str:
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    async def create_demo_users(self):
        """Criar usuários demo para teste público"""
        print("👤 Criando usuários demo...")
        
        # Proprietário demo
        proprietario = {
            "id": str(uuid.uuid4()),
            "email": "proprietario@hevea.demo",
            "password": self.hash_password("demo123"),
            "name": "José Carlos Silva",
            "user_type": "employer",
            "phone": "(68) 99988-7766",
            "company": "Fazenda São Francisco",
            "achievements": ["welcome"],
            "stats": {},
            "created_at": datetime.now(timezone.utc)
        }
        
        # Profissional demo com conquistas
        profissional = {
            "id": str(uuid.uuid4()),
            "email": "profissional@hevea.demo", 
            "password": self.hash_password("demo123"),
            "name": "Marco Antonio Santos",
            "user_type": "professional",
            "phone": "(68) 99977-5544",
            "experience_years": 12,
            "specialization": "sangrador",
            "achievements": ["welcome", "first_rating", "active_professional", "high_rated", "experienced_pro", "expert_sangrador"],
            "stats": {
                "total_ratings": 15,
                "average_rating": 4.6,
                "last_updated": datetime.now(timezone.utc).isoformat()
            },
            "created_at": datetime.now(timezone.utc)
        }
        
        # Mais profissionais para busca
        profissionais_extras = [
            {
                "id": str(uuid.uuid4()),
                "email": "ana.gerente@hevea.demo",
                "password": self.hash_password("demo123"), 
                "name": "Ana Maria Oliveira",
                "user_type": "professional",
                "phone": "(69) 99966-3322",
                "experience_years": 8,
                "specialization": "gerente",
                "achievements": ["welcome", "first_rating", "active_professional", "farm_manager"],
                "stats": {
                    "total_ratings": 7,
                    "average_rating": 4.3,
                    "last_updated": datetime.now(timezone.utc).isoformat()
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "email": "dr.carlos@hevea.demo",
                "password": self.hash_password("demo123"),
                "name": "Dr. Carlos Eduardo Costa",
                "user_type": "professional", 
                "phone": "(68) 99955-1100",
                "experience_years": 18,
                "specialization": "agronomo",
                "achievements": ["welcome", "first_rating", "active_professional", "high_rated", "certified_agronomist"],
                "stats": {
                    "total_ratings": 5,
                    "average_rating": 4.8,
                    "last_updated": datetime.now(timezone.utc).isoformat()
                },
                "created_at": datetime.now(timezone.utc)
            }
        ]
        
        # Insert users
        await self.db.users.insert_one(proprietario)
        await self.db.users.insert_one(profissional)
        for prof in profissionais_extras:
            await self.db.users.insert_one(prof)
            
        print(f"   ✅ {1 + 1 + len(profissionais_extras)} usuários demo criados")
        
        return proprietario["id"], profissional["id"]
    
    async def create_demo_property(self, owner_id: str):
        """Criar propriedade demo com registros"""
        print("🏡 Criando propriedade demo...")
        
        property_id = str(uuid.uuid4())
        property_data = {
            "id": property_id,
            "owner_id": owner_id,
            "name": "Seringal São Francisco - Lote 1",
            "location": "Rio Branco, AC",
            "culture_age_years": 15,
            "total_area_hectares": 85.5,
            "notes": "Propriedade com 850 árvores em produção. Solo argiloso, boa drenagem.",
            "created_at": datetime.now(timezone.utc),
            "is_active": True
        }
        
        await self.db.bleeding_properties.insert_one(property_data)
        
        # Criar registros dos últimos 30 dias
        records = []
        for i in range(30):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            
            # Variação realística nos dados
            sangria = i % 2 == 0  # Sangria em dias alternados
            chuva = max(0, 5 + (i % 7) * 2 - 4) if i % 4 == 0 else 0
            producao = 125 + (i % 10) * 15 if sangria else 0
            
            record = {
                "id": str(uuid.uuid4()),
                "property_id": property_id,
                "user_id": owner_id,
                "date": date,
                "sangria": sangria,
                "talhao_lote_sangria": "Talhão A1" if sangria else None,
                "reposicao": 2 if i % 5 == 0 else 0,
                "talhao_lote_reposicao": "Talhão A1" if i % 5 == 0 else None,
                "sangria_perdida": 1 if i % 12 == 0 else 0,
                "talhao_lote_sangria_perdida": "Talhão A1" if i % 12 == 0 else None,
                "fungicida": i % 15 == 0,
                "talhao_lote_fungicida": "Todos os talhões" if i % 15 == 0 else None,
                "ethrel": i % 20 == 0,
                "talhao_lote_ethrel": "Talhão B2" if i % 20 == 0 else None,
                "atividade_extra": "Limpeza de canaletas" if i % 8 == 0 else None,
                "chuva_mm": chuva,
                "producao_kg": producao,
                "observacoes": "Tempo bom para sangria" if sangria and i % 7 == 0 else None,
                "created_at": datetime.now(timezone.utc),
                "updated_at": None
            }
            records.append(record)
        
        await self.db.bleeding_records.insert_many(records)
        print(f"   ✅ Propriedade criada com {len(records)} registros")
        
        return property_id
    
    async def create_demo_marketplace(self, seller_id: str):
        """Criar produtos demo no marketplace"""
        print("🛒 Criando produtos demo no marketplace...")
        
        produtos = [
            {
                "id": str(uuid.uuid4()),
                "seller_id": seller_id,
                "title": "Fazenda 50 hectares - Seringal produtivo",
                "description": "Propriedade rural com 50 hectares de seringueiras em plena produção. Idade média das árvores: 12 anos. Produção mensal: 2.5 toneladas de látex. Localizada em região estratégica com boa infraestrutura.",
                "category": "propriedades",
                "price": 850000.0,
                "location": "Feijó, AC",
                "contact_info": "(68) 99988-7766",
                "images": [
                    "https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=800",
                    "https://images.unsplash.com/photo-1472214103451-9374bd1c798e?w=800"
                ],
                "videos": ["https://www.youtube.com/watch?v=example1"],
                "condition": "usado",
                "created_at": datetime.now(timezone.utc),
                "is_active": True,
                "featured": True,
                "featured_until": datetime.now(timezone.utc) + timedelta(days=15),
                "featured_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "seller_id": seller_id,
                "title": "Facas de sangria profissionais - Kit completo",
                "description": "Kit com 12 facas de sangria de alta qualidade. Lâminas em aço inox, cabos ergonômicos. Ideais para sangria diária. Acompanha pedra de amolar e estojo de couro.",
                "category": "ferramentas",
                "price": 480.0,
                "location": "Rio Branco, AC", 
                "contact_info": "(68) 99988-7766",
                "images": [
                    "https://images.unsplash.com/photo-1504917595217-d4dc5ebe6122?w=800"
                ],
                "videos": [],
                "condition": "novo",
                "created_at": datetime.now(timezone.utc),
                "is_active": True,
                "featured": False
            },
            {
                "id": str(uuid.uuid4()),
                "seller_id": seller_id,
                "title": "Estimulante Ethrel - 20 litros",
                "description": "Ethrel para estimulação da produção de látex. Concentração 48%. Registro no MAPA. Aumenta produtividade em até 30%. Produto lacrado, dentro da validade.",
                "category": "insumos",
                "price": 1200.0,
                "location": "Xapuri, AC",
                "contact_info": "(68) 99988-7766",
                "images": [
                    "https://images.unsplash.com/photo-1532187863486-abf9dbad1b69?w=800"
                ], 
                "videos": [],
                "condition": "novo",
                "created_at": datetime.now(timezone.utc),
                "is_active": True,
                "featured": False
            },
            {
                "id": str(uuid.uuid4()),
                "seller_id": seller_id,
                "title": "Fungicida Preventivo - Doenças do painel",
                "description": "Fungicida específico para prevenção de doenças do painel de sangria. Base cúprica. Aplicação quinzenal. Registro MAPA. Embalagem de 5 litros.",
                "category": "defensivos",
                "price": 320.0,
                "location": "Brasiléia, AC",
                "contact_info": "(68) 99988-7766", 
                "images": [
                    "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=800"
                ],
                "videos": [],
                "condition": "novo",
                "created_at": datetime.now(timezone.utc),
                "is_active": True,
                "featured": False
            },
            {
                "id": str(uuid.uuid4()),
                "seller_id": seller_id,
                "title": "Trator John Deere 5075E - Baixo KM",
                "description": "Trator agrícola John Deere 5075E, 75cv, 4x4, cabine climatizada. Apenas 450 horas de uso. Revisões em dia. Ideal para propriedades de médio porte.",
                "category": "maquinaria",
                "price": 185000.0,
                "location": "Sena Madureira, AC",
                "contact_info": "(68) 99988-7766",
                "images": [
                    "https://images.unsplash.com/photo-1523741543316-beb7fc7023d8?w=800",
                    "https://images.unsplash.com/photo-1581833971358-2c8b550f87b3?w=800"
                ],
                "videos": [],
                "condition": "seminovo",
                "created_at": datetime.now(timezone.utc),
                "is_active": True,
                "featured": False
            },
            {
                "id": str(uuid.uuid4()),
                "seller_id": seller_id,
                "title": "Baldes coletores de látex - 500 unidades",
                "description": "Lote de 500 baldes coletores de látex. Material plástico resistente a UV. Capacidade 2 litros cada. Alças reforçadas. Ideais para propriedades grandes.",
                "category": "outros",
                "price": 2800.0,
                "location": "Tarauacá, AC",
                "contact_info": "(68) 99988-7766",
                "images": [
                    "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800"
                ],
                "videos": [],
                "condition": "novo", 
                "created_at": datetime.now(timezone.utc),
                "is_active": True,
                "featured": False
            }
        ]
        
        await self.db.marketplace_items.insert_many(produtos)
        print(f"   ✅ {len(produtos)} produtos demo criados (1 por categoria)")
        
    async def create_demo_jobs(self, employer_id: str, professional_id: str):
        """Criar vagas e ofertas demo"""
        print("💼 Criando vagas e ofertas demo...")
        
        # Vaga demo
        job = {
            "id": str(uuid.uuid4()),
            "employer_id": employer_id,
            "title": "Sangrador Experiente - Seringal São Francisco",
            "description": "Procuramos sangrador experiente para trabalhar em seringal de 850 árvores. Trabalho de segunda a sábado, das 4h às 10h. Experiência mínima de 5 anos. Conhecimento em técnicas de sangria e estimulação.",
            "location": "Rio Branco, AC",
            "salary_range": "R$ 2.500 - R$ 3.200/mês + participação na produção",
            "requirements": "Experiência comprovada em sangria, conhecimento de técnicas de estimulação, pontualidade, residir na região",
            "job_type": "full-time",
            "created_at": datetime.now(timezone.utc),
            "is_active": True
        }
        
        # Oferta demo
        offer = {
            "id": str(uuid.uuid4()),
            "professional_id": professional_id,
            "title": "Sangrador Master - 15 anos de experiência",
            "description": "Sangrador com 15 anos de experiência em seringais de grande porte. Especialista em técnicas de alta produtividade e estimulação. Disponível para trabalho fixo ou consultoria.",
            "available_locations": "Acre e Rondônia",
            "expected_salary": "R$ 3.000 - R$ 4.000/mês",
            "skills": "Sangria tradicional, estimulação com Ethrel, gerenciamento de equipes, manutenção de equipamentos",
            "availability": "immediate",
            "created_at": datetime.now(timezone.utc),
            "is_active": True
        }
        
        await self.db.job_postings.insert_one(job)
        await self.db.work_offers.insert_one(offer)
        
        print("   ✅ 1 vaga + 1 oferta demo criadas")
    
    async def create_demo_ratings(self, professional_id: str, employer_id: str):
        """Criar avaliações demo para o profissional"""
        print("⭐ Criando avaliações demo...")
        
        ratings = []
        # Criar 15 avaliações para o profissional demo
        for i in range(15):
            rating = {
                "id": str(uuid.uuid4()),
                "professional_id": professional_id,
                "employer_id": employer_id,  # Na realidade seriam diferentes empregadores
                "rating": 4 + (i % 2),  # Alterna entre 4 e 5 estrelas
                "created_at": datetime.now(timezone.utc) - timedelta(days=i*10)
            }
            ratings.append(rating)
        
        await self.db.ratings.insert_many(ratings)
        print(f"   ✅ {len(ratings)} avaliações demo criadas")
    
    async def run_demo_setup(self):
        """Executar criação completa de dados demo"""
        print("🎯 Criando dados demo para HeveaTalent...")
        print("=" * 50)
        
        try:
            # Limpar dados existentes (apenas collections de demo)
            await self.db.users.delete_many({"email": {"$regex": "@hevea.demo"}})
            
            # Criar usuários
            proprietario_id, profissional_id = await self.create_demo_users()
            
            # Criar propriedade com registros
            await self.create_demo_property(proprietario_id)
            
            # Criar produtos marketplace
            await self.create_demo_marketplace(proprietario_id)
            
            # Criar vagas e ofertas
            await self.create_demo_jobs(proprietario_id, profissional_id)
            
            # Criar avaliações
            await self.create_demo_ratings(profissional_id, proprietario_id)
            
            print("=" * 50)
            print("✅ Dados demo criados com sucesso!")
            print("\n🎯 CREDENCIAIS DEMO:")
            print("👤 Proprietário: proprietario@hevea.demo / demo123")
            print("👤 Profissional: profissional@hevea.demo / demo123")
            print("👤 Ana Gerente: ana.gerente@hevea.demo / demo123")
            print("👤 Dr. Carlos: dr.carlos@hevea.demo / demo123")
            
        except Exception as e:
            print(f"❌ Erro criando dados demo: {e}")
        finally:
            self.client.close()

if __name__ == "__main__":
    creator = DemoDataCreator()
    asyncio.run(creator.run_demo_setup())