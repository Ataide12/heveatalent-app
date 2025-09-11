import requests
import sys
from datetime import datetime
import json

class HeveaTalentComprehensiveAPITester:
    def __init__(self, base_url="https://heveatalent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_credentials = {
            "email": "test@test.com",
            "password": "123456"
        }
        self.employer_token = None
        self.professional_token = None
        self.employer_user = None
        self.professional_user = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = {}

    def run_test(self, name, method, endpoint, expected_status, data=None, token=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response: {response_data}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    # ========== 1. SISTEMA DE AUTENTICAÇÃO ==========
    
    def test_authentication_system(self):
        """Test complete authentication system"""
        print("\n🔐 TESTING AUTHENTICATION SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Register Professional User
        timestamp = datetime.now().strftime('%H%M%S')
        professional_data = {
            "email": f"sangrador{timestamp}@heveatalent.com",
            "password": "123456",
            "name": "José da Silva Borges",
            "user_type": "professional",
            "phone": "(68) 99999-1234",
            "experience_years": 8,
            "specialization": "sangrador"
        }
        
        success, response = self.run_test(
            "Professional Registration",
            "POST",
            "register",
            200,
            data=professional_data
        )
        
        results['professional_registration'] = success
        if success and 'token' in response:
            self.professional_token = response['token']
            self.professional_user = response['user']
            print(f"   Professional ID: {self.professional_user['id']}")
        
        # Test 2: Register Employer User
        employer_data = {
            "email": f"fazenda{timestamp}@heveatalent.com",
            "password": "123456",
            "name": "Maria das Graças Santos",
            "user_type": "employer",
            "phone": "(68) 99999-5678",
            "company": "Fazenda São José Ltda"
        }
        
        success, response = self.run_test(
            "Employer Registration",
            "POST",
            "register",
            200,
            data=employer_data
        )
        
        results['employer_registration'] = success
        if success and 'token' in response:
            self.employer_token = response['token']
            self.employer_user = response['user']
            print(f"   Employer ID: {self.employer_user['id']}")
        
        # Test 3: Login with Professional
        if self.professional_user:
            login_data = {
                "email": self.professional_user['email'],
                "password": "123456"
            }
            
            success, response = self.run_test(
                "Professional Login",
                "POST",
                "login",
                200,
                data=login_data
            )
            results['professional_login'] = success
        
        # Test 4: Login with Employer
        if self.employer_user:
            login_data = {
                "email": self.employer_user['email'],
                "password": "123456"
            }
            
            success, response = self.run_test(
                "Employer Login",
                "POST",
                "login",
                200,
                data=login_data
            )
            results['employer_login'] = success
        
        # Test 5: JWT Token Verification
        success, response = self.run_test(
            "JWT Token Verification (Professional)",
            "GET",
            "me",
            200,
            token=self.professional_token
        )
        results['jwt_verification_professional'] = success
        
        success, response = self.run_test(
            "JWT Token Verification (Employer)",
            "GET",
            "me",
            200,
            token=self.employer_token
        )
        results['jwt_verification_employer'] = success
        
        # Test 6: Login with Test Credentials
        success, response = self.run_test(
            "Login with Test Credentials",
            "POST",
            "login",
            200,
            data=self.test_credentials
        )
        results['test_credentials_login'] = success
        
        self.test_results['authentication'] = results
        return all(results.values())

    # ========== 2. CENTRAL DE EMPREGOS ==========
    
    def test_job_center_system(self):
        """Test complete job center system"""
        print("\n💼 TESTING JOB CENTER SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Create Job Posting (Employer)
        job_data = {
            "title": "Sangrador Experiente - Heveicultura",
            "description": "Procuramos sangrador experiente para trabalhar em fazenda de seringueira. Conhecimento em técnicas de sangria, manejo de equipamentos e produtividade de látex.",
            "location": "Acre, Brasil - Região Amazônica",
            "salary_range": "R$ 2.800 - R$ 3.500",
            "requirements": "Mínimo 5 anos de experiência em heveicultura, conhecimento em técnicas de sangria, disponibilidade para trabalhar em turnos, residir na região.",
            "job_type": "full-time"
        }
        
        success, response = self.run_test(
            "Create Job Posting",
            "POST",
            "jobs",
            200,
            data=job_data,
            token=self.employer_token
        )
        
        results['create_job'] = success
        if success and 'id' in response:
            self.created_job_id = response['id']
            print(f"   Created Job ID: {self.created_job_id}")
        
        # Test 2: List All Jobs
        success, response = self.run_test(
            "List All Jobs",
            "GET",
            "jobs",
            200
        )
        
        results['list_jobs'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} jobs available")
        
        # Test 3: Get My Jobs (Employer)
        success, response = self.run_test(
            "Get My Jobs (Employer)",
            "GET",
            "my-jobs",
            200,
            token=self.employer_token
        )
        
        results['get_my_jobs'] = success
        if success and isinstance(response, list):
            print(f"   Employer has {len(response)} jobs posted")
        
        # Test 4: Create Work Offer (Professional)
        offer_data = {
            "title": "Sangrador Qualificado - 8 Anos de Experiência",
            "description": "Sangrador com 8 anos de experiência em heveicultura oferece serviços especializados. Conhecimento avançado em técnicas de sangria, manejo sustentável e maximização da produtividade de látex.",
            "available_locations": "Acre, Rondônia, Amazonas",
            "expected_salary": "R$ 3.200",
            "skills": "Técnicas avançadas de sangria, manejo de equipamentos, conhecimento em produtividade de látex, experiência com diferentes clones de seringueira.",
            "availability": "immediate"
        }
        
        success, response = self.run_test(
            "Create Work Offer",
            "POST",
            "work-offers",
            200,
            data=offer_data,
            token=self.professional_token
        )
        
        results['create_offer'] = success
        if success and 'id' in response:
            self.created_offer_id = response['id']
            print(f"   Created Offer ID: {self.created_offer_id}")
        
        # Test 5: List All Work Offers
        success, response = self.run_test(
            "List All Work Offers",
            "GET",
            "work-offers",
            200
        )
        
        results['list_offers'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} work offers available")
        
        # Test 6: Get My Offers (Professional)
        success, response = self.run_test(
            "Get My Offers (Professional)",
            "GET",
            "my-offers",
            200,
            token=self.professional_token
        )
        
        results['get_my_offers'] = success
        if success and isinstance(response, list):
            print(f"   Professional has {len(response)} offers posted")
        
        # Test 7: Job Management - Deactivate Job
        if hasattr(self, 'created_job_id'):
            success, response = self.run_test(
                "Deactivate Job Posting",
                "PUT",
                f"jobs/{self.created_job_id}/deactivate",
                200,
                token=self.employer_token
            )
            results['deactivate_job'] = success
        
        self.test_results['job_center'] = results
        return all(results.values())

    # ========== 3. MARKETPLACE ==========
    
    def test_marketplace_system(self):
        """Test complete marketplace system"""
        print("\n🛒 TESTING MARKETPLACE SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Create Marketplace Items for All Categories
        categories = ["propriedades", "ferramentas", "insumos", "defensivos", "maquinaria", "outros"]
        
        for category in categories:
            item_data = {
                "title": f"Produto {category.title()} - Heveicultura",
                "description": f"Excelente produto para heveicultura na categoria {category}. Ideal para propriedades de seringueira.",
                "category": category,
                "price": 1500.00 if category == "propriedades" else 250.00,
                "location": "Acre, Brasil",
                "contact_info": "Maria Santos - (68) 99999-0000 - maria@fazenda.com.br",
                "condition": "novo",
                "images": [
                    f"https://example.com/{category}1.jpg",
                    f"https://example.com/{category}2.jpg",
                    f"https://example.com/{category}3.jpg"
                ],
                "videos": [
                    f"https://youtube.com/watch?v={category}123",
                    f"https://example.com/{category}_demo.mp4"
                ]
            }
            
            success, response = self.run_test(
                f"Create {category.title()} Item",
                "POST",
                "marketplace",
                200,
                data=item_data,
                token=self.employer_token
            )
            
            results[f'create_{category}'] = success
            if success and 'id' in response:
                if not hasattr(self, 'marketplace_items'):
                    self.marketplace_items = {}
                self.marketplace_items[category] = response['id']
                print(f"   Created {category} item ID: {response['id']}")
        
        # Test 2: List All Marketplace Items
        success, response = self.run_test(
            "List All Marketplace Items",
            "GET",
            "marketplace",
            200
        )
        
        results['list_marketplace'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} marketplace items")
            
            # Verify images and videos are working for all categories
            for item in response:
                category = item.get('category')
                images = item.get('images', [])
                videos = item.get('videos', [])
                print(f"     {category}: {len(images)} images, {len(videos)} videos")
        
        # Test 3: Filter by Category
        for category in categories:
            success, response = self.run_test(
                f"Filter by {category.title()}",
                "GET",
                f"marketplace?category={category}",
                200
            )
            results[f'filter_{category}'] = success
        
        # Test 4: Get My Marketplace Items
        success, response = self.run_test(
            "Get My Marketplace Items",
            "GET",
            "my-marketplace",
            200,
            token=self.employer_token
        )
        
        results['get_my_marketplace'] = success
        if success and isinstance(response, list):
            print(f"   User has {len(response)} marketplace items")
        
        self.test_results['marketplace'] = results
        return all(results.values())

    # ========== 4. SISTEMA DE SELOS/CONQUISTAS ==========
    
    def test_achievements_system(self):
        """Test complete achievements/badges system"""
        print("\n🏆 TESTING ACHIEVEMENTS/BADGES SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Get Achievement Definitions
        success, response = self.run_test(
            "Get Achievement Definitions",
            "GET",
            "achievements/definitions",
            200
        )
        
        results['get_definitions'] = success
        if success and 'achievements' in response:
            achievements = response['achievements']
            print(f"   Found {len(achievements)} achievement types defined")
            for key, achievement in achievements.items():
                print(f"     {achievement['icon']} {achievement['name']} - {achievement['tier']}")
        
        # Test 2: Rate Professional (Employer rates Professional)
        success, response = self.run_test(
            "Rate Professional",
            "POST",
            f"rate-professional?professional_id={self.professional_user['id']}&rating=5",
            200,
            token=self.employer_token
        )
        
        results['rate_professional'] = success
        
        # Test 3: Get Professional Stats (Employer view)
        success, response = self.run_test(
            "Get Professional Stats",
            "GET",
            f"professional-stats/{self.professional_user['id']}",
            200,
            token=self.employer_token
        )
        
        results['get_professional_stats'] = success
        if success:
            print(f"   Professional: {response.get('name')}")
            print(f"   Achievements: {response.get('achievements', [])}")
            print(f"   Stats: {response.get('stats', {})}")
        
        # Test 4: Search Professionals (No filters)
        success, response = self.run_test(
            "Search Professionals (No filters)",
            "GET",
            "professionals",
            200,
            token=self.employer_token
        )
        
        results['search_professionals'] = success
        if success and 'professionals' in response:
            professionals = response['professionals']
            print(f"   Found {len(professionals)} professionals")
            print(f"   Filters available: {response.get('filters_available', {})}")
        
        # Test 5: Search Professionals by Specialization
        success, response = self.run_test(
            "Search Professionals by Specialization",
            "GET",
            "professionals?specialization=sangrador",
            200,
            token=self.employer_token
        )
        
        results['search_by_specialization'] = success
        if success and 'professionals' in response:
            professionals = response['professionals']
            print(f"   Found {len(professionals)} sangradores")
        
        # Test 6: Search with Rating Filter
        success, response = self.run_test(
            "Search Professionals with Rating Filter",
            "GET",
            "professionals?min_rating=4.0",
            200,
            token=self.employer_token
        )
        
        results['search_by_rating'] = success
        
        # Test 7: Search with Achievement Filter
        success, response = self.run_test(
            "Search Professionals with Achievement Filter",
            "GET",
            "professionals?achievement_filter=experienced_pro",
            200,
            token=self.employer_token
        )
        
        results['search_by_achievement'] = success
        
        self.test_results['achievements'] = results
        return all(results.values())

    # ========== 5. CALENDÁRIO DE SANGRIA ==========
    
    def test_bleeding_calendar_system(self):
        """Test complete bleeding calendar system"""
        print("\n📅 TESTING BLEEDING CALENDAR SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Create Bleeding Property
        property_data = {
            "name": "Fazenda Seringueira HeveaTalent",
            "location": "Acre, Brasil - Região Amazônica",
            "culture_age_years": 15,
            "total_area_hectares": 250.5,
            "notes": "Propriedade com seringueiras em plena produção, solo adequado para heveicultura, sistema de sangria em painel aberto."
        }
        
        success, response = self.run_test(
            "Create Bleeding Property",
            "POST",
            "bleeding-properties",
            200,
            data=property_data,
            token=self.employer_token
        )
        
        results['create_property'] = success
        if success and 'id' in response:
            self.bleeding_property_id = response['id']
            print(f"   Created Property ID: {self.bleeding_property_id}")
        
        # Test 2: Get Bleeding Properties
        success, response = self.run_test(
            "Get Bleeding Properties",
            "GET",
            "bleeding-properties",
            200,
            token=self.employer_token
        )
        
        results['get_properties'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} bleeding properties")
        
        # Test 3: Create Daily Records with All Columns
        if hasattr(self, 'bleeding_property_id'):
            daily_records = [
                {
                    "property_id": self.bleeding_property_id,
                    "date": "2025-01-15",
                    "sangria": True,
                    "talhao_lote_sangria": "Talhão Norte A1",
                    "reposicao": 3,
                    "talhao_lote_reposicao": "Talhão Sul B2",
                    "sangria_perdida": 1,
                    "talhao_lote_sangria_perdida": "Talhão Norte A1",
                    "fungicida": True,
                    "talhao_lote_fungicida": "Talhão Leste C3",
                    "ethrel": False,
                    "atividade_extra": "Limpeza das tigelas e manutenção dos canais de sangria",
                    "chuva_mm": 15.5,
                    "producao_kg": 45.8,
                    "observacoes": "Dia produtivo, boa qualidade do látex coletado"
                },
                {
                    "property_id": self.bleeding_property_id,
                    "date": "2025-01-16",
                    "sangria": True,
                    "talhao_lote_sangria": "Talhão Sul B2",
                    "reposicao": 2,
                    "talhao_lote_reposicao": "Talhão Norte A1",
                    "sangria_perdida": 0,
                    "fungicida": False,
                    "ethrel": True,
                    "talhao_lote_ethrel": "Talhão Oeste D4",
                    "atividade_extra": "Aplicação de ethrel para estimular produção",
                    "chuva_mm": 8.2,
                    "producao_kg": 52.3,
                    "observacoes": "Aplicação de ethrel realizada conforme cronograma"
                },
                {
                    "property_id": self.bleeding_property_id,
                    "date": "2025-01-17",
                    "sangria": False,
                    "reposicao": 5,
                    "talhao_lote_reposicao": "Talhão Central E5",
                    "sangria_perdida": 0,
                    "fungicida": True,
                    "talhao_lote_fungicida": "Talhão Norte A1",
                    "ethrel": False,
                    "atividade_extra": "Dia de descanso das árvores - manutenção geral",
                    "chuva_mm": 22.1,
                    "producao_kg": 0.0,
                    "observacoes": "Chuva intensa - dia de manutenção e reposição"
                }
            ]
            
            for i, record_data in enumerate(daily_records):
                success, response = self.run_test(
                    f"Create Daily Record {i+1}",
                    "POST",
                    "bleeding-records",
                    200,
                    data=record_data,
                    token=self.employer_token
                )
                results[f'create_record_{i+1}'] = success
                if success and 'id' in response:
                    if i == 0:  # Store first record for update test
                        self.bleeding_record_id = response['id']
        
        # Test 4: Get Bleeding Records
        if hasattr(self, 'bleeding_property_id'):
            success, response = self.run_test(
                "Get Bleeding Records",
                "GET",
                f"bleeding-records/{self.bleeding_property_id}",
                200,
                token=self.employer_token
            )
            
            results['get_records'] = success
            if success and isinstance(response, list):
                print(f"   Found {len(response)} bleeding records")
        
        # Test 5: Get Records by Month
        if hasattr(self, 'bleeding_property_id'):
            success, response = self.run_test(
                "Get Records by Month",
                "GET",
                f"bleeding-records/{self.bleeding_property_id}?month=2025-01",
                200,
                token=self.employer_token
            )
            
            results['get_records_by_month'] = success
            if success and isinstance(response, list):
                print(f"   Found {len(response)} records for January 2025")
        
        # Test 6: Update Bleeding Record
        if hasattr(self, 'bleeding_record_id'):
            update_data = {
                "sangria": False,
                "talhao_lote_sangria": None,
                "reposicao": 7,
                "talhao_lote_reposicao": "Talhão Atualizado F6",
                "chuva_mm": 25.3,
                "producao_kg": 0.0,
                "observacoes": "Registro atualizado - chuva mais intensa que o previsto, sem sangria"
            }
            
            success, response = self.run_test(
                "Update Bleeding Record",
                "PUT",
                f"bleeding-records/{self.bleeding_record_id}",
                200,
                data=update_data,
                token=self.employer_token
            )
            
            results['update_record'] = success
        
        # Test 7: Monthly Summary (Intelligent Calculation)
        if hasattr(self, 'bleeding_property_id'):
            success, response = self.run_test(
                "Monthly Summary Calculation",
                "GET",
                f"bleeding-records/{self.bleeding_property_id}/summary?month=2025-01",
                200,
                token=self.employer_token
            )
            
            results['monthly_summary'] = success
            if success and 'summary' in response:
                summary = response['summary']
                print(f"   Monthly Summary for January 2025:")
                print(f"     Total Chuva: {summary.get('total_chuva_mm', 0)} mm")
                print(f"     Total Produção: {summary.get('total_producao_kg', 0)} kg")
                print(f"     Dias de Sangria: {summary.get('total_sangria_dias', 0)}")
                print(f"     Total Reposições: {summary.get('total_reposicao', 0)}")
                print(f"     Total Sangria Perdida: {summary.get('total_sangria_perdida', 0)}")
                print(f"     Aplicações Fungicida: {summary.get('total_fungicida_aplicacoes', 0)}")
                print(f"     Aplicações Ethrel: {summary.get('total_ethrel_aplicacoes', 0)}")
        
        # Test 8: Delete Bleeding Record
        if hasattr(self, 'bleeding_record_id'):
            success, response = self.run_test(
                "Delete Bleeding Record",
                "DELETE",
                f"bleeding-records/{self.bleeding_record_id}",
                200,
                token=self.employer_token
            )
            
            results['delete_record'] = success
        
        self.test_results['bleeding_calendar'] = results
        return all(results.values())

    # ========== 6. SISTEMA DE PLANOS ==========
    
    def test_subscription_plans_system(self):
        """Test complete subscription plans system"""
        print("\n💳 TESTING SUBSCRIPTION PLANS SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Get All Subscription Plans
        success, response = self.run_test(
            "Get All Subscription Plans",
            "GET",
            "subscription-plans",
            200
        )
        
        results['get_all_plans'] = success
        if success:
            if 'professional_plans' in response:
                prof_plans = response['professional_plans']
                emp_plans = response['employer_plans']
                print(f"   Professional Plans: {len(prof_plans)}")
                print(f"   Employer Plans: {len(emp_plans)}")
            else:
                print(f"   Total Plans: {len(response) if isinstance(response, list) else 'N/A'}")
        
        # Test 2: Get Professional Plans
        success, response = self.run_test(
            "Get Professional Plans",
            "GET",
            "subscription-plans?user_type=professional",
            200
        )
        
        results['get_professional_plans'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} professional plans")
            for plan in response:
                print(f"     {plan['name']}: R$ {plan['price_monthly']}/mês")
        
        # Test 3: Get Employer Plans
        success, response = self.run_test(
            "Get Employer Plans",
            "GET",
            "subscription-plans?user_type=employer",
            200
        )
        
        results['get_employer_plans'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} employer plans")
            for plan in response:
                print(f"     {plan['name']}: R$ {plan['price_monthly']}/mês (R$ {plan['price_yearly']}/ano)")
        
        # Test 4: Get Current User Subscription
        success, response = self.run_test(
            "Get Current Subscription (Professional)",
            "GET",
            "my-subscription",
            200,
            token=self.professional_token
        )
        
        results['get_current_subscription_prof'] = success
        if success:
            print(f"   Professional Plan: {response.get('plan_name', 'N/A')}")
            print(f"   Status: {response.get('status', 'N/A')}")
        
        success, response = self.run_test(
            "Get Current Subscription (Employer)",
            "GET",
            "my-subscription",
            200,
            token=self.employer_token
        )
        
        results['get_current_subscription_emp'] = success
        if success:
            print(f"   Employer Plan: {response.get('plan_name', 'N/A')}")
            print(f"   Status: {response.get('status', 'N/A')}")
        
        # Test 5: Subscribe to Free Plan (Professional)
        success, response = self.run_test(
            "Subscribe to Free Professional Plan",
            "POST",
            "subscribe/prof_free",
            200,
            token=self.professional_token
        )
        
        results['subscribe_free_prof'] = success
        if success:
            print(f"   Professional Free Plan: {response.get('message', 'N/A')}")
        
        # Test 6: Subscribe to Free Plan (Employer)
        success, response = self.run_test(
            "Subscribe to Free Employer Plan",
            "POST",
            "subscribe/emp_basic",
            200,
            token=self.employer_token
        )
        
        results['subscribe_free_emp'] = success
        if success:
            print(f"   Employer Free Plan: {response.get('message', 'N/A')}")
        
        # Test 7: Check Plan Limits - Create Property
        success, response = self.run_test(
            "Check Plan Limits - Create Property",
            "GET",
            "check-plan-limits/create_property",
            200,
            token=self.employer_token
        )
        
        results['check_limits_property'] = success
        if success:
            print(f"   Property Limit: {response.get('message', 'N/A')}")
        
        # Test 8: Check Plan Limits - Create Job
        success, response = self.run_test(
            "Check Plan Limits - Create Job",
            "GET",
            "check-plan-limits/create_job",
            200,
            token=self.employer_token
        )
        
        results['check_limits_job'] = success
        if success:
            print(f"   Job Limit: {response.get('message', 'N/A')}")
        
        # Test 9: Check Plan Limits - Create Marketplace Item
        success, response = self.run_test(
            "Check Plan Limits - Create Marketplace Item",
            "GET",
            "check-plan-limits/create_marketplace_item",
            200,
            token=self.employer_token
        )
        
        results['check_limits_marketplace'] = success
        if success:
            print(f"   Marketplace Limit: {response.get('message', 'N/A')}")
        
        self.test_results['subscription_plans'] = results
        return all(results.values())

    # ========== 7. SISTEMA PIX PARA ANÚNCIOS DESTACADOS ==========
    
    def test_pix_payment_system(self):
        """Test PIX payment system for featured listings"""
        print("\n💰 TESTING PIX PAYMENT SYSTEM")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Create Marketplace Item for PIX Testing
        if not hasattr(self, 'marketplace_items') or not self.marketplace_items:
            item_data = {
                "title": "Trator John Deere 5075E - Seminovo para Heveicultura",
                "description": "Trator agrícola em excelente estado, ideal para propriedades de heveicultura. Motor 75cv, 4x4, com implementos inclusos para manejo de seringueira.",
                "category": "maquinaria",
                "price": 95000.00,
                "location": "Acre, Brasil",
                "contact_info": "João Silva - (68) 99999-9999 - joao@fazenda.com.br",
                "condition": "seminovo",
                "images": ["https://example.com/trator1.jpg", "https://example.com/trator2.jpg"],
                "videos": ["https://youtube.com/watch?v=trator123"]
            }
            
            success, response = self.run_test(
                "Create Item for PIX Testing",
                "POST",
                "marketplace",
                200,
                data=item_data,
                token=self.employer_token
            )
            
            if success and 'id' in response:
                self.pix_test_item_id = response['id']
        
        # Test 2: Create PIX Payment for Featured Listing
        if hasattr(self, 'pix_test_item_id'):
            payment_data = {
                "item_id": self.pix_test_item_id,
                "amount": 39.90,
                "customer_name": "João Silva Santos",
                "customer_email": "joao@fazenda.com.br",
                "customer_document": "12345678901",  # CPF
                "days": 15
            }
            
            success, response = self.run_test(
                "Create PIX Payment",
                "POST",
                f"marketplace/{self.pix_test_item_id}/feature/payment",
                200,
                data=payment_data,
                token=self.employer_token
            )
            
            results['create_pix_payment'] = success
            if success and 'payment_id' in response:
                self.pix_payment_id = response['payment_id']
                print(f"   Payment ID: {self.pix_payment_id}")
                print(f"   Amount: R$ {response.get('amount', 0)}")
                print(f"   Status: {response.get('status', 'unknown')}")
                print(f"   PIX Code: {response.get('pix_code', 'N/A')[:50]}...")
        
        # Test 3: Get Payment Status
        if hasattr(self, 'pix_payment_id'):
            success, response = self.run_test(
                "Get PIX Payment Status",
                "GET",
                f"marketplace/payments/{self.pix_payment_id}",
                200,
                token=self.employer_token
            )
            
            results['get_payment_status'] = success
            if success:
                print(f"   Payment Status: {response.get('status', 'unknown')}")
                print(f"   Amount: R$ {response.get('amount', 0)}")
        
        # Test 4: List User Payments
        success, response = self.run_test(
            "List User Payments",
            "GET",
            "marketplace/payments",
            200,
            token=self.employer_token
        )
        
        results['list_payments'] = success
        if success and isinstance(response, list):
            print(f"   Found {len(response)} payments in history")
        
        # Test 5: PIX Webhook Simulation
        if hasattr(self, 'pix_payment_id'):
            webhook_payload = {
                "event_type": "payment.paid",
                "payment_id": f"pagbrasil_{self.pix_payment_id}",
                "status": "paid",
                "amount": 39.90,
                "currency": "BRL",
                "paid_at": datetime.now().isoformat()
            }
            
            success, response = self.run_test(
                "PIX Webhook Processing",
                "POST",
                "webhooks/pix",
                200,
                data=webhook_payload
            )
            
            results['webhook_processing'] = success
            if success:
                print(f"   Webhook Response: {response.get('message', 'N/A')}")
        
        self.test_results['pix_payments'] = results
        return all(results.values())

    # ========== 8. APIS GERAIS ==========
    
    def test_general_apis(self):
        """Test general APIs and system functionality"""
        print("\n🔧 TESTING GENERAL APIS")
        print("=" * 60)
        
        results = {}
        
        # Test 1: Search Professionals (General API)
        success, response = self.run_test(
            "Search Professionals API",
            "GET",
            "professionals",
            200,
            token=self.employer_token
        )
        
        results['search_professionals_api'] = success
        if success and 'professionals' in response:
            print(f"   Found {len(response['professionals'])} professionals")
        
        # Test 2: Professional Rating System
        success, response = self.run_test(
            "Rate Professional API",
            "POST",
            f"rate-professional?professional_id={self.professional_user['id']}&rating=5",
            200,
            token=self.employer_token
        )
        
        results['rating_system'] = success
        
        # Test 3: User Profile Management
        success, response = self.run_test(
            "Get User Profile",
            "GET",
            "me",
            200,
            token=self.professional_token
        )
        
        results['profile_management'] = success
        if success:
            print(f"   User: {response.get('name', 'N/A')}")
            print(f"   Type: {response.get('user_type', 'N/A')}")
            print(f"   Achievements: {len(response.get('achievements', []))}")
        
        # Test 4: Credits System
        success, response = self.run_test(
            "Get User Credits",
            "GET",
            "my-credits",
            200,
            token=self.employer_token
        )
        
        results['credits_system'] = success
        if success:
            print(f"   Credits Balance: R$ {response.get('balance', 0)}")
        
        # Test 5: Referral System
        success, response = self.run_test(
            "Create Referral Code",
            "POST",
            "referral-code",
            200,
            token=self.employer_token
        )
        
        results['referral_system'] = success
        if success:
            print(f"   Referral Code: {response.get('code', 'N/A')}")
        
        self.test_results['general_apis'] = results
        return all(results.values())

    def run_comprehensive_test(self):
        """Run all comprehensive tests"""
        print("🚀 STARTING COMPREHENSIVE HEVEATALENT BACKEND TEST")
        print("=" * 80)
        print("Testing all systems as requested in the review:")
        print("1. Sistema de Autenticação")
        print("2. Central de Empregos") 
        print("3. Marketplace")
        print("4. Sistema de Selos/Conquistas")
        print("5. Calendário de Sangria")
        print("6. Sistema de Planos")
        print("7. Sistema PIX")
        print("8. APIs Gerais")
        print("=" * 80)
        
        test_sequence = [
            ("🔐 SISTEMA DE AUTENTICAÇÃO", self.test_authentication_system),
            ("💼 CENTRAL DE EMPREGOS", self.test_job_center_system),
            ("🛒 MARKETPLACE", self.test_marketplace_system),
            ("🏆 SISTEMA DE SELOS/CONQUISTAS", self.test_achievements_system),
            ("📅 CALENDÁRIO DE SANGRIA", self.test_bleeding_calendar_system),
            ("💳 SISTEMA DE PLANOS", self.test_subscription_plans_system),
            ("💰 SISTEMA PIX", self.test_pix_payment_system),
            ("🔧 APIS GERAIS", self.test_general_apis),
        ]
        
        failed_systems = []
        
        for system_name, test_func in test_sequence:
            print(f"\n{'='*20} {system_name} {'='*20}")
            try:
                if not test_func():
                    failed_systems.append(system_name)
                    print(f"❌ {system_name} - SOME TESTS FAILED")
                else:
                    print(f"✅ {system_name} - ALL TESTS PASSED")
            except Exception as e:
                failed_systems.append(system_name)
                print(f"❌ {system_name} - FAILED WITH EXCEPTION: {str(e)}")
        
        # Print comprehensive results
        self.print_comprehensive_results(failed_systems)
        
        return len(failed_systems) == 0

    def print_comprehensive_results(self, failed_systems):
        """Print comprehensive test results"""
        print(f"\n{'='*80}")
        print(f"📊 COMPREHENSIVE TEST RESULTS - HEVEATALENT BACKEND")
        print(f"{'='*80}")
        print(f"Total API calls made: {self.tests_run}")
        print(f"Successful API calls: {self.tests_passed}")
        print(f"Failed API calls: {self.tests_run - self.tests_passed}")
        print(f"Overall success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        print(f"\n🎯 SYSTEM-BY-SYSTEM RESULTS:")
        print("-" * 80)
        
        for system, results in self.test_results.items():
            total_tests = len(results)
            passed_tests = sum(1 for result in results.values() if result)
            success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
            
            status = "✅ WORKING" if success_rate == 100 else "⚠️ PARTIAL" if success_rate >= 70 else "❌ ISSUES"
            
            print(f"{system.upper():25} | {passed_tests:2}/{total_tests:2} tests | {success_rate:5.1f}% | {status}")
            
            # Show failed tests
            failed_tests = [test for test, result in results.items() if not result]
            if failed_tests:
                print(f"                          Failed: {', '.join(failed_tests)}")
        
        print(f"\n🔥 FUNCTIONALITY STATUS SUMMARY:")
        print("-" * 80)
        
        # Authentication System
        auth_results = self.test_results.get('authentication', {})
        auth_working = all(auth_results.values()) if auth_results else False
        print(f"🔐 Sistema de Autenticação:     {'✅ FUNCIONANDO' if auth_working else '❌ COM PROBLEMAS'}")
        
        # Job Center
        job_results = self.test_results.get('job_center', {})
        job_working = all(job_results.values()) if job_results else False
        print(f"💼 Central de Empregos:         {'✅ FUNCIONANDO' if job_working else '❌ COM PROBLEMAS'}")
        
        # Marketplace
        market_results = self.test_results.get('marketplace', {})
        market_working = all(market_results.values()) if market_results else False
        print(f"🛒 Marketplace:                 {'✅ FUNCIONANDO' if market_working else '❌ COM PROBLEMAS'}")
        
        # Achievements
        achieve_results = self.test_results.get('achievements', {})
        achieve_working = all(achieve_results.values()) if achieve_results else False
        print(f"🏆 Sistema de Selos/Conquistas: {'✅ FUNCIONANDO' if achieve_working else '❌ COM PROBLEMAS'}")
        
        # Bleeding Calendar
        bleeding_results = self.test_results.get('bleeding_calendar', {})
        bleeding_working = all(bleeding_results.values()) if bleeding_results else False
        print(f"📅 Calendário de Sangria:       {'✅ FUNCIONANDO' if bleeding_working else '❌ COM PROBLEMAS'}")
        
        # Subscription Plans
        plans_results = self.test_results.get('subscription_plans', {})
        plans_working = all(plans_results.values()) if plans_results else False
        print(f"💳 Sistema de Planos:           {'✅ FUNCIONANDO' if plans_working else '❌ COM PROBLEMAS'}")
        
        # PIX Payments
        pix_results = self.test_results.get('pix_payments', {})
        pix_working = all(pix_results.values()) if pix_results else False
        print(f"💰 Sistema PIX:                 {'✅ FUNCIONANDO' if pix_working else '❌ COM PROBLEMAS'}")
        
        # General APIs
        general_results = self.test_results.get('general_apis', {})
        general_working = all(general_results.values()) if general_results else False
        print(f"🔧 APIs Gerais:                 {'✅ FUNCIONANDO' if general_working else '❌ COM PROBLEMAS'}")
        
        if failed_systems:
            print(f"\n❌ SYSTEMS WITH ISSUES:")
            for system in failed_systems:
                print(f"   - {system}")
        else:
            print(f"\n🎉 ALL SYSTEMS WORKING PERFECTLY!")
            print("✅ HeveaTalent backend is fully functional and ready for production!")
        
        print(f"\n📋 DOCUMENTATION COMPLETE")
        print("All currently working functionalities have been documented and tested.")
        print("=" * 80)

def main():
    tester = HeveaTalentComprehensiveAPITester()
    success = tester.run_comprehensive_test()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())