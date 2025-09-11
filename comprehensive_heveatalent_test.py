import requests
import sys
from datetime import datetime
import json

class ComprehensiveHeveaTalentTester:
    def __init__(self, base_url="https://rubber-market.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.employer_token = None
        self.professional_token = None
        self.employer_user = None
        self.professional_user = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, token=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'

        self.tests_run += 1
        print(f"🔍 Testing {name}...")
        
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
                print(f"✅ {name} - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ {name} - Expected {expected_status}, got {response.status_code}")
                self.failed_tests.append(name)
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ {name} - Error: {str(e)}")
            self.failed_tests.append(name)
            return False, {}

    def test_authentication_system(self):
        """Test Sistema de Autenticação - Login/registro profissionais e proprietários"""
        print("\n🔐 TESTING AUTHENTICATION SYSTEM")
        print("=" * 60)
        
        # Test employer registration
        timestamp = datetime.now().strftime('%H%M%S')
        employer_data = {
            "email": f"proprietario{timestamp}@heveatalent.com",
            "password": "123456",
            "name": "João Silva Proprietário",
            "user_type": "employer",
            "phone": "(68) 99999-9999",
            "company": "Fazenda HeveaTalent"
        }
        
        success, response = self.run_test(
            "Employer Registration",
            "POST",
            "register",
            200,
            data=employer_data
        )
        
        if success and 'token' in response:
            self.employer_token = response['token']
            self.employer_user = response['user']
            print(f"   ✅ Employer registered: {self.employer_user['id']}")
        else:
            return False
            
        # Test professional registration
        professional_data = {
            "email": f"profissional{timestamp}@heveatalent.com",
            "password": "123456",
            "name": "Maria Santos Profissional",
            "user_type": "professional",
            "phone": "(68) 88888-8888",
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
        
        if success and 'token' in response:
            self.professional_token = response['token']
            self.professional_user = response['user']
            print(f"   ✅ Professional registered: {self.professional_user['id']}")
        else:
            return False
            
        # Test login with test credentials
        test_login_data = {
            "email": "test@test.com",
            "password": "123456"
        }
        
        success, response = self.run_test(
            "Test Credentials Login",
            "POST",
            "login",
            200,
            data=test_login_data
        )
        
        if success:
            print(f"   ✅ Test credentials working")
        
        # Test get current user
        success, response = self.run_test(
            "Get Current User Info",
            "GET",
            "me",
            200,
            token=self.employer_token
        )
        
        return success

    def test_job_center(self):
        """Test Central de Empregos - Publicação e busca de vagas"""
        print("\n💼 TESTING JOB CENTER")
        print("=" * 60)
        
        # Create job posting
        job_data = {
            "title": "Sangrador Experiente - Heveicultura",
            "description": "Procuramos sangrador experiente para trabalhar em fazenda de seringueira. Conhecimento em técnicas modernas de sangria e manejo sustentável.",
            "location": "Acre, Brasil",
            "salary_range": "R$ 2.800 - R$ 4.200",
            "requirements": "Mínimo 5 anos de experiência, conhecimento em heveicultura, disponibilidade para residir na fazenda.",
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
        
        if success and 'id' in response:
            job_id = response['id']
            print(f"   ✅ Job created: {job_id}")
        else:
            return False
            
        # Create work offer
        offer_data = {
            "title": "Sangrador Qualificado Disponível",
            "description": "Sangrador com 8 anos de experiência em heveicultura, especialista em técnicas de sangria sustentável e produtividade de látex.",
            "available_locations": "Acre, Rondônia, Amazonas",
            "expected_salary": "R$ 3.500",
            "skills": "Sangria, manejo de equipamentos, controle de qualidade do látex, técnicas sustentáveis",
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
        
        if success and 'id' in response:
            offer_id = response['id']
            print(f"   ✅ Work offer created: {offer_id}")
        else:
            return False
            
        # Get all jobs
        success, response = self.run_test(
            "Get All Jobs",
            "GET",
            "jobs",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} jobs available")
        else:
            return False
            
        # Get all work offers
        success, response = self.run_test(
            "Get All Work Offers",
            "GET",
            "work-offers",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} work offers available")
            return True
        
        return False

    def test_marketplace(self):
        """Test Marketplace - Produtos, categorias, imagens/vídeos"""
        print("\n🛒 TESTING MARKETPLACE")
        print("=" * 60)
        
        # Test all categories with images/videos
        categories = ["propriedades", "ferramentas", "insumos", "defensivos", "maquinaria", "outros"]
        
        for category in categories:
            item_data = {
                "title": f"Produto {category.title()} - HeveaTalent",
                "description": f"Produto de qualidade para heveicultura na categoria {category}. Ideal para propriedades de seringueira.",
                "category": category,
                "price": 1500.00 + (categories.index(category) * 500),
                "location": "Acre, Brasil",
                "contact_info": "João Silva - (68) 99999-9999 - joao@heveatalent.com",
                "condition": "novo",
                "images": [
                    f"https://example.com/{category}1.jpg",
                    f"https://example.com/{category}2.jpg",
                    f"https://example.com/{category}3.jpg"
                ],
                "videos": [
                    f"https://youtube.com/watch?v={category}demo",
                    f"https://example.com/{category}demo.mp4"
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
            
            if success and 'id' in response:
                print(f"   ✅ {category.title()} item created with {len(item_data['images'])} images and {len(item_data['videos'])} videos")
            else:
                return False
        
        # Get all marketplace items
        success, response = self.run_test(
            "Get All Marketplace Items",
            "GET",
            "marketplace",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} marketplace items")
            
            # Verify images/videos are returned
            for item in response:
                if item.get('images') and item.get('videos'):
                    print(f"   ✅ Item '{item['title'][:30]}...' has {len(item['images'])} images and {len(item['videos'])} videos")
            
            return True
        
        return False

    def test_bleeding_calendar(self):
        """Test Calendário de Sangria - Registros diários, propriedades, talhões"""
        print("\n📅 TESTING BLEEDING CALENDAR")
        print("=" * 60)
        
        # Create bleeding property
        property_data = {
            "name": "Fazenda HeveaTalent Sangria",
            "location": "Acre, Brasil - Região de Alta Produtividade",
            "culture_age_years": 15,
            "total_area_hectares": 200.0,
            "notes": "Propriedade especializada em heveicultura com sistema de sangria otimizado"
        }
        
        success, response = self.run_test(
            "Create Bleeding Property",
            "POST",
            "bleeding-properties",
            200,
            data=property_data,
            token=self.employer_token
        )
        
        if success and 'id' in response:
            property_id = response['id']
            print(f"   ✅ Property created: {property_id}")
        else:
            return False
            
        # Create daily records with talhões
        records_data = [
            {
                "property_id": property_id,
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
                "atividade_extra": "Manutenção dos canais de sangria",
                "chuva_mm": 12.5,
                "producao_kg": 48.7,
                "observacoes": "Dia produtivo com boa qualidade do látex"
            },
            {
                "property_id": property_id,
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
                "chuva_mm": 8.3,
                "producao_kg": 52.1,
                "observacoes": "Aplicação de ethrel conforme cronograma"
            }
        ]
        
        for i, record_data in enumerate(records_data):
            success, response = self.run_test(
                f"Create Daily Record {i+1}",
                "POST",
                "bleeding-records",
                200,
                data=record_data,
                token=self.employer_token
            )
            
            if success and 'id' in response:
                print(f"   ✅ Record {i+1} created with talhão data")
                if i == 0:
                    record_id = response['id']
            else:
                return False
        
        # Test monthly summary
        success, response = self.run_test(
            "Monthly Summary",
            "GET",
            f"bleeding-records/{property_id}/summary?month=2025-01",
            200,
            token=self.employer_token
        )
        
        if success and 'summary' in response:
            summary = response['summary']
            print(f"   ✅ Monthly summary: {summary['total_producao_kg']} kg, {summary['total_chuva_mm']} mm chuva")
        else:
            return False
            
        # Test record deletion
        success, response = self.run_test(
            "Delete Bleeding Record",
            "DELETE",
            f"bleeding-records/{record_id}",
            200,
            token=self.employer_token
        )
        
        if success:
            print(f"   ✅ Record deletion working")
            return True
        
        return False

    def test_achievements_system(self):
        """Test Sistema de Selos/Conquistas - Avaliações, badges, banco de talentos"""
        print("\n🏆 TESTING ACHIEVEMENTS SYSTEM")
        print("=" * 60)
        
        # Get achievement definitions
        success, response = self.run_test(
            "Get Achievement Definitions",
            "GET",
            "achievements/definitions",
            200
        )
        
        if success and 'achievements' in response:
            achievements = response['achievements']
            print(f"   ✅ Found {len(achievements)} achievement types")
        else:
            return False
            
        # Rate professional (only employers can rate)
        success, response = self.run_test(
            "Rate Professional",
            "POST",
            f"rate-professional?professional_id={self.professional_user['id']}&rating=5",
            200,
            token=self.employer_token
        )
        
        if success:
            print(f"   ✅ Professional rating successful")
        else:
            return False
            
        # Get professional stats
        success, response = self.run_test(
            "Get Professional Stats",
            "GET",
            f"professional-stats/{self.professional_user['id']}",
            200,
            token=self.employer_token
        )
        
        if success and 'achievements' in response:
            achievements = response['achievements']
            print(f"   ✅ Professional has {len(achievements)} achievements")
        else:
            return False
            
        # Search professionals (banco de talentos)
        success, response = self.run_test(
            "Search Professionals",
            "GET",
            "professionals?specialization=sangrador",
            200,
            token=self.employer_token
        )
        
        if success and 'professionals' in response:
            professionals = response['professionals']
            print(f"   ✅ Found {len(professionals)} professionals in talent bank")
            return True
        
        return False

    def test_subscription_plans(self):
        """Test Sistema de Planos - Assinaturas freemium, validação de limites"""
        print("\n💳 TESTING SUBSCRIPTION PLANS")
        print("=" * 60)
        
        # Get subscription plans for employers
        success, response = self.run_test(
            "Get Employer Plans",
            "GET",
            "subscription-plans?user_type=employer",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} employer plans")
            for plan in response:
                print(f"     - {plan['name']}: R$ {plan['price_monthly']}/mês")
        else:
            return False
            
        # Get subscription plans for professionals
        success, response = self.run_test(
            "Get Professional Plans",
            "GET",
            "subscription-plans?user_type=professional",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} professional plans")
            for plan in response:
                print(f"     - {plan['name']}: R$ {plan['price_monthly']}/mês")
        else:
            return False
            
        # Get current subscription
        success, response = self.run_test(
            "Get Current Subscription",
            "GET",
            "my-subscription",
            200,
            token=self.employer_token
        )
        
        if success:
            plan_name = response.get('plan_name', 'Unknown')
            print(f"   ✅ Current plan: {plan_name}")
        else:
            return False
            
        # Check plan limits
        success, response = self.run_test(
            "Check Property Creation Limit",
            "GET",
            "check-plan-limits/create_property",
            200,
            token=self.employer_token
        )
        
        if success and 'allowed' in response:
            allowed = response['allowed']
            message = response.get('message', '')
            print(f"   ✅ Property creation: {'Allowed' if allowed else 'Blocked'} - {message}")
        else:
            return False
            
        # Subscribe to free plan
        success, response = self.run_test(
            "Subscribe to Free Plan",
            "POST",
            "subscribe/emp_basic",
            200,
            token=self.employer_token
        )
        
        if success:
            print(f"   ✅ Free plan subscription successful")
            return True
        
        return False

    def test_pix_payments(self):
        """Test PIX Payments - Integração para Featured Listings"""
        print("\n💰 TESTING PIX PAYMENTS")
        print("=" * 60)
        
        # First create a marketplace item
        item_data = {
            "title": "Trator para Featured Listing Test",
            "description": "Trator para teste do sistema PIX de Featured Listings",
            "category": "maquinaria",
            "price": 75000.00,
            "location": "Acre, Brasil",
            "contact_info": "Test - (68) 99999-9999",
            "condition": "seminovo"
        }
        
        success, response = self.run_test(
            "Create Item for PIX Test",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.employer_token
        )
        
        if success and 'id' in response:
            item_id = response['id']
            print(f"   ✅ Test item created: {item_id}")
        else:
            return False
            
        # Create PIX payment
        payment_data = {
            "item_id": item_id,
            "amount": 39.90,
            "customer_name": "João Silva Santos",
            "customer_email": "joao@heveatalent.com",
            "customer_document": "12345678901",
            "days": 15
        }
        
        success, response = self.run_test(
            "Create PIX Payment",
            "POST",
            f"marketplace/{item_id}/feature/payment",
            200,
            data=payment_data,
            token=self.employer_token
        )
        
        if success and 'payment_id' in response:
            payment_id = response['payment_id']
            print(f"   ✅ PIX payment created: {payment_id}")
            print(f"   ✅ QR Code generated: {len(response.get('qr_code_base64', ''))} chars")
            print(f"   ✅ PIX Code: {response.get('pix_code', '')[:50]}...")
        else:
            return False
            
        # Get payment status
        success, response = self.run_test(
            "Get Payment Status",
            "GET",
            f"marketplace/payments/{payment_id}",
            200,
            token=self.employer_token
        )
        
        if success and 'status' in response:
            status = response['status']
            amount = response.get('amount', 0)
            print(f"   ✅ Payment status: {status}, Amount: R$ {amount}")
        else:
            return False
            
        # List user payments
        success, response = self.run_test(
            "List User Payments",
            "GET",
            "marketplace/payments",
            200,
            token=self.employer_token
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} payments in history")
            return True
        
        return False

    def test_general_apis(self):
        """Test APIs Gerais - Busca profissionais, perfis, dados"""
        print("\n🔍 TESTING GENERAL APIS")
        print("=" * 60)
        
        # Get user credits
        success, response = self.run_test(
            "Get User Credits",
            "GET",
            "my-credits",
            200,
            token=self.employer_token
        )
        
        if success and 'balance' in response:
            balance = response['balance']
            print(f"   ✅ User credits: R$ {balance}")
        else:
            return False
            
        # Create referral code
        success, response = self.run_test(
            "Create Referral Code",
            "POST",
            "referral-code",
            200,
            token=self.employer_token
        )
        
        if success and 'code' in response:
            referral_code = response['code']
            print(f"   ✅ Referral code created: {referral_code}")
        else:
            return False
            
        # Search professionals with filters
        success, response = self.run_test(
            "Search Professionals with Filters",
            "GET",
            "professionals?specialization=sangrador&min_rating=4.0",
            200,
            token=self.employer_token
        )
        
        if success and 'professionals' in response:
            professionals = response['professionals']
            print(f"   ✅ Found {len(professionals)} professionals matching filters")
        else:
            return False
            
        # Get my marketplace items
        success, response = self.run_test(
            "Get My Marketplace Items",
            "GET",
            "my-marketplace",
            200,
            token=self.employer_token
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ Found {len(response)} my marketplace items")
            return True
        
        return False

    def run_comprehensive_test(self):
        """Run comprehensive test of all HeveaTalent systems"""
        print("🚀 COMPREHENSIVE HEVEATALENT SYSTEM TEST")
        print("=" * 80)
        print("Testing ALL systems after frontend compilation fix")
        print("Credentials: test@test.com / 123456")
        print("=" * 80)
        
        # Test all systems
        systems = [
            ("Authentication System", self.test_authentication_system),
            ("Job Center", self.test_job_center),
            ("Marketplace", self.test_marketplace),
            ("Bleeding Calendar", self.test_bleeding_calendar),
            ("Achievements System", self.test_achievements_system),
            ("Subscription Plans", self.test_subscription_plans),
            ("PIX Payments", self.test_pix_payments),
            ("General APIs", self.test_general_apis)
        ]
        
        system_results = {}
        
        for system_name, test_func in systems:
            print(f"\n{'='*20} {system_name.upper()} {'='*20}")
            try:
                result = test_func()
                system_results[system_name] = result
                if result:
                    print(f"✅ {system_name} - ALL TESTS PASSED")
                else:
                    print(f"❌ {system_name} - SOME TESTS FAILED")
            except Exception as e:
                system_results[system_name] = False
                print(f"❌ {system_name} - EXCEPTION: {str(e)}")
        
        # Final results
        print(f"\n{'='*80}")
        print("🎯 COMPREHENSIVE TEST RESULTS")
        print(f"{'='*80}")
        print(f"Total API calls: {self.tests_run}")
        print(f"Successful calls: {self.tests_passed}")
        print(f"Failed calls: {self.tests_run - self.tests_passed}")
        print(f"Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        print(f"\n📊 SYSTEM STATUS:")
        all_systems_working = True
        for system_name, result in system_results.items():
            status = "✅ WORKING" if result else "❌ ISSUES"
            print(f"   {system_name}: {status}")
            if not result:
                all_systems_working = False
        
        if self.failed_tests:
            print(f"\n❌ Failed individual tests:")
            for test in self.failed_tests:
                print(f"   - {test}")
        
        print(f"\n🎉 FINAL VERDICT:")
        if all_systems_working:
            print("✅ ALL HEVEATALENT SYSTEMS ARE 100% FUNCTIONAL!")
            print("✅ NO FUNCTIONALITY LOST AFTER FRONTEND FIX!")
            print("✅ BACKEND READY FOR PRODUCTION!")
        else:
            print("⚠️  Some systems have issues that need attention")
            
        return all_systems_working

def main():
    tester = ComprehensiveHeveaTalentTester()
    return tester.run_comprehensive_test()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)