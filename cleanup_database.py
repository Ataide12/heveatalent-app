#!/usr/bin/env python3
"""
HeveaTalent - Database Cleanup Script
Limpa dados de teste e deixa apenas 1 exemplo de cada categoria
"""

import asyncio
import motor.motor_asyncio
import os
from datetime import datetime, timezone

# Database configuration
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'test_database')

class DatabaseCleaner:
    def __init__(self):
        self.client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
        self.db = self.client[DB_NAME]
    
    async def cleanup_users(self):
        """Remove test users, keep only demo examples"""
        print("🧹 Limpando usuários de teste...")
        
        # Remove users with test emails
        test_patterns = ['test@', 'teste@', 'demo@', 'exemplo@', 'mobile@', 'design@', 'marketplace@']
        
        total_removed = 0
        for pattern in test_patterns:
            result = await self.db.users.delete_many({
                "email": {"$regex": pattern, "$options": "i"}
            })
            total_removed += result.deleted_count
        
        print(f"   ✅ Removidos {total_removed} usuários de teste")
        
        # Keep only 2 demo users (1 employer, 1 professional)
        demo_employer = {
            "id": "demo_employer_001",
            "email": "proprietario@hevea.demo",
            "name": "João Silva - Proprietário Demo",
            "user_type": "employer",
            "phone": "(68) 99999-0001",
            "company": "Fazenda Modelo Acre Ltda",
            "created_at": datetime.now(timezone.utc)
        }
        
        demo_professional = {
            "id": "demo_professional_001", 
            "email": "profissional@hevea.demo",
            "name": "Maria Santos - Profissional Demo",
            "user_type": "professional",
            "phone": "(68) 99999-0002",
            "specialization": "Sangria e Manejo de Seringueiras",
            "experience_years": 8,
            "created_at": datetime.now(timezone.utc)
        }
        
        # Insert demo users
        await self.db.users.insert_one(demo_employer)
        await self.db.users.insert_one(demo_professional)
        print("   ✅ Criados 2 usuários demo")
    
    async def cleanup_marketplace(self):
        """Keep only 1 example of each category"""
        print("🛒 Limpando marketplace...")
        
        # Remove all existing items
        result = await self.db.marketplace_items.delete_many({})
        print(f"   ✅ Removidos {result.deleted_count} itens do marketplace")
        
        # Create 1 example for each category
        demo_items = [
            {
                "id": "demo_propriedade_001",
                "seller_id": "demo_employer_001",
                "title": "Fazenda de Seringueira - 50 Hectares",
                "description": "Propriedade modelo com 50 hectares de seringueiras em produção. Localizada no Acre, com acesso facilitado e infraestrutura completa para heveicultura.",
                "category": "propriedades",
                "price": 450000.00,
                "location": "Acre, Brasil - Região Amazônica",
                "contact_info": "João Silva - (68) 99999-0001",
                "condition": "usado",
                "images": [
                    "https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=500",
                    "https://images.unsplash.com/photo-1574263867128-acb5b4fd2e8b?w=500"
                ],
                "featured": False,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": "demo_insumo_001",
                "seller_id": "demo_employer_001", 
                "title": "Fertilizante NPK 20-05-20 - Para Seringueiras",
                "description": "Fertilizante mineral misto granulado, fórmula específica para heveicultura. Promove crescimento saudável e aumenta produtividade das seringueiras.",
                "category": "insumos",
                "price": 95.50,
                "location": "São Paulo, Brasil",
                "contact_info": "João Silva - (68) 99999-0001",
                "condition": "novo",
                "images": [
                    "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=500"
                ],
                "featured": False,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": "demo_ferramenta_001",
                "seller_id": "demo_employer_001",
                "title": "Faca de Sangria Profissional - Aço Inox",
                "description": "Faca de sangria para seringueiras, lâmina em aço inoxidável, cabo ergonômico. Ideal para sangria precisa e duradoura das árvores.",
                "category": "ferramentas", 
                "price": 45.90,
                "location": "Rondônia, Brasil",
                "contact_info": "João Silva - (68) 99999-0001",
                "condition": "novo",
                "images": [
                    "https://images.unsplash.com/photo-1567067327051-0ff5a7b87e7a?w=500"
                ],
                "featured": True,
                "featured_until": datetime.now(timezone.utc).replace(day=28),
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": "demo_maquina_001",
                "seller_id": "demo_employer_001",
                "title": "Microtrator Yanmar 1145D - 4x4",
                "description": "Microtrator Yanmar 1145D, 14cv, 4x4, direção mecânica. Perfeito para manejo de seringueiras em espaços reduzidos e operações de precisão.",
                "category": "maquinaria",
                "price": 28500.00,
                "location": "Pará, Brasil", 
                "contact_info": "João Silva - (68) 99999-0001",
                "condition": "seminovo",
                "images": [
                    "https://images.unsplash.com/photo-1581833971602-8a9b82556e8e?w=500"
                ],
                "featured": False,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": "demo_defensivo_001",
                "seller_id": "demo_employer_001",
                "title": "Fungicida Mancozeb 800 WP - 1kg",
                "description": "Fungicida sistêmico para controle de doenças foliares em seringueiras. Proteção eficaz contra antracnose e outras doenças fúngicas.",
                "category": "defensivos",
                "price": 67.80,
                "location": "Goiás, Brasil",
                "contact_info": "João Silva - (68) 99999-0001",
                "condition": "novo",
                "images": [
                    "https://images.unsplash.com/photo-1566888596782-c7f41cc184c5?w=500"
                ],
                "featured": False,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": "demo_outros_001",
                "seller_id": "demo_employer_001",
                "title": "Baldes Coletores de Látex - Kit 50 unidades",
                "description": "Kit com 50 baldes coletores de látex, material resistente e durável. Essencial para coleta eficiente da produção de seringueiras.",
                "category": "outros",
                "price": 189.90,
                "location": "Amazonas, Brasil",
                "contact_info": "João Silva - (68) 99999-0001", 
                "condition": "novo",
                "images": [
                    "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=500"
                ],
                "featured": False,
                "created_at": datetime.now(timezone.utc)
            }
        ]
        
        await self.db.marketplace_items.insert_many(demo_items)
        print(f"   ✅ Criados {len(demo_items)} itens demo (1 por categoria)")
    
    async def cleanup_jobs(self):
        """Keep only 1 example job and work offer"""
        print("💼 Limpando vagas e ofertas...")
        
        # Remove all existing
        jobs_removed = await self.db.job_postings.delete_many({})
        offers_removed = await self.db.work_offers.delete_many({})
        
        print(f"   ✅ Removidas {jobs_removed.deleted_count} vagas")
        print(f"   ✅ Removidas {offers_removed.deleted_count} ofertas")
        
        # Create demo job
        demo_job = {
            "id": "demo_job_001",
            "employer_id": "demo_employer_001",
            "title": "Sangrador de Seringueira - Experiência Comprovada",
            "description": "Buscamos sangrador experiente para trabalhar em fazenda de 50 hectares. Conhecimento em técnicas de sangria, cronograma de produção e cuidados com as árvores.",
            "salary_range": "R$ 2.500 - R$ 3.200",
            "location": "Acre, Brasil",
            "requirements": "Mínimo 3 anos de experiência, conhecimento em calendário de sangria, responsabilidade",
            "available_locations": "Acre, Rondônia, Amazonas",
            "expected_start_date": "2025-02-01",
            "created_at": datetime.now(timezone.utc),
            "active": True
        }
        
        # Create demo work offer
        demo_offer = {
            "id": "demo_offer_001", 
            "professional_id": "demo_professional_001",
            "title": "Serviços de Sangria e Manejo - Profissional Experiente",
            "description": "Ofereço serviços especializados em sangria de seringueiras, manejo sustentável e consultoria em heveicultura. 8 anos de experiência no setor.",
            "specialization": "Sangria, Manejo, Consultoria",
            "hourly_rate": "R$ 35/hora",
            "available_locations": "Acre, Rondônia, Pará",
            "experience_description": "8 anos trabalhando com heveicultura, especialista em técnicas de sangria que maximizam produção sem prejudicar as árvores.",
            "created_at": datetime.now(timezone.utc),
            "active": True
        }
        
        await self.db.job_postings.insert_one(demo_job)
        await self.db.work_offers.insert_one(demo_offer) 
        print("   ✅ Criados 1 vaga e 1 oferta demo")
    
    async def cleanup_calendar(self):
        """Keep only 1 example property with some records"""
        print("📅 Limpando calendário de sangria...")
        
        # Remove all existing
        properties_removed = await self.db.bleeding_properties.delete_many({})
        records_removed = await self.db.bleeding_records.delete_many({})
        
        print(f"   ✅ Removidas {properties_removed.deleted_count} propriedades")
        print(f"   ✅ Removidos {records_removed.deleted_count} registros")
        
        # Create demo property
        demo_property = {
            "id": "demo_property_001",
            "owner_id": "demo_employer_001", 
            "name": "Seringal Modelo - Demo",
            "location": "Acre, Brasil - Região Amazônica",
            "culture_age_years": 12,
            "total_area_hectares": 25.5,
            "notes": "Propriedade modelo para demonstração do sistema de calendário de sangria",
            "created_at": datetime.now(timezone.utc)
        }
        
        # Create some demo records
        demo_records = [
            {
                "id": "demo_record_001",
                "user_id": "demo_employer_001",
                "property_id": "demo_property_001",
                "date": "2025-01-15",
                "sangria": True,
                "talhao_lote_sangria": "Talhão Norte A1",
                "reposicao": 2,
                "talhao_lote_reposicao": "Talhão Sul B2", 
                "sangria_perdida": 0,
                "fungicida": True,
                "talhao_lote_fungicida": "Talhão Norte A1",
                "ethrel": False,
                "atividade_extra": "Manutenção de equipamentos",
                "chuva_mm": 12.5,
                "producao_kg": 28.7,
                "observacoes": "Dia produtivo, árvores saudáveis",
                "created_at": datetime.now(timezone.utc)
            }
        ]
        
        await self.db.bleeding_properties.insert_one(demo_property)
        await self.db.bleeding_records.insert_many(demo_records)
        print("   ✅ Criada 1 propriedade demo com registros")
    
    async def cleanup_payments(self):
        """Remove all test payments"""
        print("💳 Limpando pagamentos de teste...")
        
        result = await self.db.pix_payments.delete_many({})
        print(f"   ✅ Removidos {result.deleted_count} pagamentos de teste")
    
    async def run_cleanup(self):
        """Run complete database cleanup"""
        print("🚀 Iniciando limpeza completa do banco de dados...")
        print("=" * 50)
        
        await self.cleanup_users()
        await self.cleanup_marketplace() 
        await self.cleanup_jobs()
        await self.cleanup_calendar()
        await self.cleanup_payments()
        
        print("=" * 50)
        print("✅ Limpeza concluída com sucesso!")
        print("\n📊 Estado final do banco:")
        print("   👥 2 usuários demo")
        print("   🛒 6 produtos demo (1 por categoria)")
        print("   💼 1 vaga + 1 oferta demo")
        print("   📅 1 propriedade demo com registros")
        print("   💳 0 pagamentos de teste")
        
        self.client.close()

async def main():
    cleaner = DatabaseCleaner()
    await cleaner.run_cleanup()

if __name__ == "__main__":
    asyncio.run(main())