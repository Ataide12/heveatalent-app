import requests
import sys
from datetime import datetime
import json

class HeveaTalentAchievementsAPITester:
    def __init__(self, base_url="https://heveatalent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        
        # Test users for different scenarios
        self.employer_basic_token = None
        self.employer_professional_token = None
        self.employer_premium_token = None
        self.employer_enterprise_token = None
        
        self.professional_sangrador_token = None
        self.professional_gerente_token = None
        self.professional_agronomo_token = None
        
        # User IDs for testing
        self.professional_sangrador_id = None
        self.professional_gerente_id = None
        self.professional_agronomo_id = None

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
                    if isinstance(response_data, dict) and len(str(response_data)) < 1000:
                        print(f"   Response: {response_data}")
                    elif isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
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

    def create_test_users(self):
        """Create test users for different scenarios"""
        print("\n🔧 CREATING TEST USERS FOR ACHIEVEMENTS SYSTEM")
        print("=" * 60)
        
        timestamp = datetime.now().strftime('%H%M%S')
        
        # Create employers with different subscription plans
        employers = [
            {
                "name": "Proprietário Básico",
                "email": f"basico{timestamp}@fazenda.com",
                "company": "Fazenda Básica Ltda",
                "plan": "emp_basic"
            },
            {
                "name": "Proprietário Profissional", 
                "email": f"profissional{timestamp}@fazenda.com",
                "company": "Fazenda Profissional Ltda",
                "plan": "emp_professional"
            },
            {
                "name": "Proprietário Premium",
                "email": f"premium{timestamp}@fazenda.com", 
                "company": "Fazenda Premium Ltda",
                "plan": "emp_premium"
            },
            {
                "name": "Proprietário Empresarial",
                "email": f"empresarial{timestamp}@fazenda.com",
                "company": "Agronegócio Empresarial S.A.",
                "plan": "emp_enterprise"
            }
        ]
        
        # Create professionals with different specializations
        professionals = [
            {
                "name": "Carlos Silva Santos",
                "email": f"sangrador{timestamp}@profissional.com",
                "specialization": "sangrador",
                "experience_years": 8,
                "phone": "(68) 99999-1111"
            },
            {
                "name": "Ana Maria Oliveira",
                "email": f"gerente{timestamp}@profissional.com", 
                "specialization": "gerente",
                "experience_years": 12,
                "phone": "(68) 99999-2222"
            },
            {
                "name": "Dr. João Pedro Costa",
                "email": f"agronomo{timestamp}@profissional.com",
                "specialization": "agronomo", 
                "experience_years": 15,
                "phone": "(68) 99999-3333"
            }
        ]
        
        # Register employers
        for i, employer in enumerate(employers):
            employer_data = {
                "email": employer["email"],
                "password": "teste123",
                "name": employer["name"],
                "user_type": "employer",
                "phone": "(68) 99999-0000",
                "company": employer["company"]
            }
            
            success, response = self.run_test(
                f"Register {employer['name']}",
                "POST",
                "register",
                200,
                data=employer_data
            )
            
            if success and 'token' in response:
                token = response['token']
                
                # Subscribe to the appropriate plan
                if employer['plan'] != 'emp_basic':  # Basic is default, no need to subscribe
                    plan_success, plan_response = self.run_test(
                        f"Subscribe {employer['name']} to {employer['plan']}",
                        "POST",
                        f"subscribe/{employer['plan']}",
                        200,
                        token=token
                    )
                    
                    if not plan_success:
                        print(f"❌ Failed to subscribe {employer['name']} to {employer['plan']}")
                
                if i == 0:
                    self.employer_basic_token = token
                elif i == 1:
                    self.employer_professional_token = token
                elif i == 2:
                    self.employer_premium_token = token
                elif i == 3:
                    self.employer_enterprise_token = token
                    
                print(f"✅ {employer['name']} created with plan {employer['plan']}")
            else:
                print(f"❌ Failed to create {employer['name']}")
                return False
        
        # Register professionals
        for i, professional in enumerate(professionals):
            professional_data = {
                "email": professional["email"],
                "password": "teste123",
                "name": professional["name"],
                "user_type": "professional",
                "phone": professional["phone"],
                "experience_years": professional["experience_years"],
                "specialization": professional["specialization"]
            }
            
            success, response = self.run_test(
                f"Register {professional['name']} ({professional['specialization']})",
                "POST", 
                "register",
                200,
                data=professional_data
            )
            
            if success and 'token' in response:
                if i == 0:  # sangrador
                    self.professional_sangrador_token = response['token']
                    self.professional_sangrador_id = response['user']['id']
                elif i == 1:  # gerente
                    self.professional_gerente_token = response['token']
                    self.professional_gerente_id = response['user']['id']
                elif i == 2:  # agronomo
                    self.professional_agronomo_token = response['token']
                    self.professional_agronomo_id = response['user']['id']
                    
                print(f"✅ {professional['name']} created as {professional['specialization']}")
            else:
                print(f"❌ Failed to create {professional['name']}")
                return False
        
        return True

    def test_achievement_definitions_endpoint(self):
        """Test GET /api/achievements/definitions - Verificar 10 tipos de conquistas com tiers corretos"""
        print("\n🏆 TESTING ACHIEVEMENT DEFINITIONS ENDPOINT")
        print("=" * 60)
        
        success, response = self.run_test(
            "GET Achievement Definitions",
            "GET",
            "achievements/definitions",
            200
        )
        
        if not success:
            return False
            
        # Verify structure
        if 'achievements' not in response or 'tiers' not in response:
            print("❌ Missing 'achievements' or 'tiers' in response")
            return False
            
        achievements = response['achievements']
        tiers = response['tiers']
        
        # Verify we have exactly 10 achievement types
        expected_achievements = [
            'welcome', 'first_rating', 'active_professional', 'high_rated',
            'experienced_pro', 'top_professional', 'master_sangrador',
            'expert_sangrador', 'farm_manager', 'certified_agronomist'
        ]
        
        if len(achievements) != 10:
            print(f"❌ Expected 10 achievements, got {len(achievements)}")
            return False
            
        for achievement in expected_achievements:
            if achievement not in achievements:
                print(f"❌ Missing achievement: {achievement}")
                return False
                
        print(f"✅ All 10 expected achievements found")
        
        # Verify tier structure
        expected_tiers = ['basic', 'bronze', 'silver', 'gold', 'platinum', 'diamond', 'specialist']
        
        for tier in expected_tiers:
            if tier not in tiers:
                print(f"❌ Missing tier: {tier}")
                return False
            if 'color' not in tiers[tier] or 'level' not in tiers[tier]:
                print(f"❌ Tier {tier} missing color or level")
                return False
                
        print(f"✅ All 7 tiers correctly structured")
        
        # Verify specific achievement details
        welcome = achievements.get('welcome', {})
        if welcome.get('tier') != 'basic' or welcome.get('name') != 'Bem-vindo':
            print(f"❌ Welcome achievement incorrectly configured")
            return False
            
        master_sangrador = achievements.get('master_sangrador', {})
        if master_sangrador.get('tier') != 'diamond' or '50+' not in master_sangrador.get('description', ''):
            print(f"❌ Master sangrador achievement incorrectly configured")
            return False
            
        print(f"✅ Achievement definitions endpoint working correctly")
        return True

    def test_rate_professional_endpoint(self):
        """Test POST /api/rate-professional - Testar avaliação de profissionais (1-5 estrelas)"""
        print("\n⭐ TESTING RATE PROFESSIONAL ENDPOINT")
        print("=" * 60)
        
        if not self.professional_sangrador_id or not self.employer_basic_token:
            print("❌ Missing required test users")
            return False
            
        # Test 1: Valid rating (5 stars)
        success, response = self.run_test(
            "Rate Professional - 5 Stars",
            "POST",
            f"rate-professional?professional_id={self.professional_sangrador_id}&rating=5",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        # Test 2: Valid rating (3 stars)
        success, response = self.run_test(
            "Rate Professional - 3 Stars", 
            "POST",
            f"rate-professional?professional_id={self.professional_sangrador_id}&rating=3",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        # Test 3: Invalid rating (0 stars - should fail)
        success, response = self.run_test(
            "Rate Professional - Invalid Rating (0)",
            "POST",
            f"rate-professional?professional_id={self.professional_sangrador_id}&rating=0",
            400,  # Should fail
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        # Test 4: Invalid rating (6 stars - should fail)
        success, response = self.run_test(
            "Rate Professional - Invalid Rating (6)",
            "POST", 
            f"rate-professional?professional_id={self.professional_sangrador_id}&rating=6",
            400,  # Should fail
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        # Test 5: Professional trying to rate (should fail)
        success, response = self.run_test(
            "Professional Trying to Rate (Should Fail)",
            "POST",
            f"rate-professional?professional_id={self.professional_gerente_id}&rating=4",
            403,  # Should fail - only employers can rate
            token=self.professional_sangrador_token
        )
        
        if not success:
            return False
            
        print("✅ Rate professional endpoint working correctly")
        return True

    def test_professional_stats_endpoint(self):
        """Test GET /api/professional-stats/{professional_id} - Stats detalhadas para proprietários"""
        print("\n📊 TESTING PROFESSIONAL STATS ENDPOINT")
        print("=" * 60)
        
        if not self.professional_sangrador_id or not self.employer_basic_token:
            print("❌ Missing required test users")
            return False
            
        # Test 1: Employer accessing professional stats
        success, response = self.run_test(
            "Get Professional Stats (Employer)",
            "GET",
            f"professional-stats/{self.professional_sangrador_id}",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        # Verify response structure
        expected_fields = ['name', 'achievements', 'stats', 'experience_years', 'specialization']
        for field in expected_fields:
            if field not in response:
                print(f"❌ Missing field in stats response: {field}")
                return False
                
        print(f"✅ Professional stats structure correct")
        print(f"   Name: {response.get('name')}")
        print(f"   Specialization: {response.get('specialization')}")
        print(f"   Experience: {response.get('experience_years')} years")
        print(f"   Achievements: {response.get('achievements', [])}")
        print(f"   Stats: {response.get('stats', {})}")
        
        # Test 2: Professional trying to access stats (should fail)
        success, response = self.run_test(
            "Professional Accessing Stats (Should Fail)",
            "GET",
            f"professional-stats/{self.professional_gerente_id}",
            403,  # Should fail - only employers can see detailed stats
            token=self.professional_sangrador_token
        )
        
        if not success:
            return False
            
        # Test 3: Non-existent professional
        success, response = self.run_test(
            "Non-existent Professional Stats",
            "GET",
            "professional-stats/nonexistent-id-12345",
            404,  # Should fail - professional not found
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        print("✅ Professional stats endpoint working correctly")
        return True

    def test_professionals_search_basic(self):
        """Test GET /api/professionals (sem filtros) - Todos os profissionais"""
        print("\n🔍 TESTING PROFESSIONALS SEARCH - BASIC")
        print("=" * 60)
        
        if not self.employer_basic_token:
            print("❌ Missing employer token")
            return False
            
        # Test 1: Get all professionals (no filters)
        success, response = self.run_test(
            "Get All Professionals (No Filters)",
            "GET",
            "professionals",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        # Verify response structure
        if 'professionals' not in response or 'total' not in response:
            print("❌ Missing 'professionals' or 'total' in response")
            return False
            
        professionals = response['professionals']
        total = response['total']
        
        print(f"✅ Found {total} professionals")
        
        if len(professionals) > 0:
            prof = professionals[0]
            expected_fields = ['id', 'name', 'specialization', 'experience_years', 'achievements']
            for field in expected_fields:
                if field not in prof:
                    print(f"❌ Missing field in professional data: {field}")
                    return False
                    
            print(f"✅ Professional data structure correct")
            print(f"   Sample: {prof.get('name')} - {prof.get('specialization')} ({prof.get('experience_years')} years)")
        
        # Verify filters_available and plan_info
        if 'filters_available' not in response or 'plan_info' not in response:
            print("❌ Missing 'filters_available' or 'plan_info' in response")
            return False
            
        filters = response['filters_available']
        plan_info = response['plan_info']
        
        print(f"✅ Filters available: {filters}")
        print(f"✅ Plan info: {plan_info}")
        
        return True

    def test_professionals_search_by_specialization(self):
        """Test GET /api/professionals?specialization=sangrador - Filtro por especialização"""
        print("\n🔍 TESTING PROFESSIONALS SEARCH - BY SPECIALIZATION")
        print("=" * 60)
        
        if not self.employer_basic_token:
            print("❌ Missing employer token")
            return False
            
        # Test 1: Filter by sangrador specialization
        success, response = self.run_test(
            "Get Professionals - Sangrador Specialization",
            "GET",
            "professionals?specialization=sangrador",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        professionals = response.get('professionals', [])
        
        # Verify all returned professionals are sangradores
        for prof in professionals:
            if prof.get('specialization') != 'sangrador':
                print(f"❌ Non-sangrador found in sangrador filter: {prof.get('specialization')}")
                return False
                
        print(f"✅ Found {len(professionals)} sangrador professionals")
        
        # Test 2: Filter by gerente specialization
        success, response = self.run_test(
            "Get Professionals - Gerente Specialization",
            "GET",
            "professionals?specialization=gerente",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        professionals = response.get('professionals', [])
        
        # Verify all returned professionals are gerentes
        for prof in professionals:
            if prof.get('specialization') != 'gerente':
                print(f"❌ Non-gerente found in gerente filter: {prof.get('specialization')}")
                return False
                
        print(f"✅ Found {len(professionals)} gerente professionals")
        
        # Test 3: Filter by agronomo specialization
        success, response = self.run_test(
            "Get Professionals - Agronomo Specialization",
            "GET",
            "professionals?specialization=agronomo",
            200,
            token=self.employer_basic_token
        )
        
        if not success:
            return False
            
        professionals = response.get('professionals', [])
        
        # Verify all returned professionals are agronomos
        for prof in professionals:
            if prof.get('specialization') != 'agronomo':
                print(f"❌ Non-agronomo found in agronomo filter: {prof.get('specialization')}")
                return False
                
        print(f"✅ Found {len(professionals)} agronomo professionals")
        
        return True

    def test_professionals_search_premium_features(self):
        """Test premium features: min_rating and achievement_filter"""
        print("\n💎 TESTING PROFESSIONALS SEARCH - PREMIUM FEATURES")
        print("=" * 60)
        
        # Test with different plan levels
        plan_tokens = [
            ("Basic Plan", self.employer_basic_token),
            ("Professional Plan", self.employer_professional_token), 
            ("Premium Plan", self.employer_premium_token),
            ("Enterprise Plan", self.employer_enterprise_token)
        ]
        
        for plan_name, token in plan_tokens:
            if not token:
                print(f"❌ Missing token for {plan_name}")
                continue
                
            print(f"\n--- Testing {plan_name} ---")
            
            # Test 1: Rating filter (premium feature)
            success, response = self.run_test(
                f"{plan_name} - Rating Filter (min_rating=4.0)",
                "GET",
                "professionals?min_rating=4.0",
                200,
                token=token
            )
            
            if success:
                filters = response.get('filters_available', {})
                plan_info = response.get('plan_info', {})
                
                print(f"   Rating filter available: {filters.get('rating_filter', False)}")
                print(f"   Achievement filter available: {filters.get('achievement_filter', False)}")
                print(f"   Detailed stats available: {filters.get('detailed_stats', False)}")
                print(f"   Current plan: {plan_info.get('current_plan', 'unknown')}")
                
                if plan_info.get('upgrade_message'):
                    print(f"   Upgrade message: {plan_info.get('upgrade_message')}")
            
            # Test 2: Achievement filter (premium feature)
            success, response = self.run_test(
                f"{plan_name} - Achievement Filter (high_rated)",
                "GET", 
                "professionals?achievement_filter=high_rated",
                200,
                token=token
            )
            
            if success:
                professionals = response.get('professionals', [])
                print(f"   Professionals with high_rated achievement: {len(professionals)}")
                
                # Check if premium data is included based on plan
                if len(professionals) > 0:
                    prof = professionals[0]
                    has_rating = 'average_rating' in prof
                    has_total_ratings = 'total_ratings' in prof
                    
                    print(f"   Includes average_rating: {has_rating}")
                    print(f"   Includes total_ratings: {has_total_ratings}")
        
        return True

    def test_automatic_achievements_logic(self):
        """Test automatic achievement assignment logic"""
        print("\n🤖 TESTING AUTOMATIC ACHIEVEMENTS LOGIC")
        print("=" * 60)
        
        if not all([self.professional_sangrador_id, self.professional_gerente_id, self.professional_agronomo_id]):
            print("❌ Missing professional IDs")
            return False
            
        # Create multiple employer accounts to give ratings
        timestamp = datetime.now().strftime('%H%M%S')
        employer_tokens = []
        
        for i in range(5):
            employer_data = {
                "email": f"avaliador{i}{timestamp}@fazenda.com",
                "password": "teste123",
                "name": f"Avaliador {i+1}",
                "user_type": "employer",
                "phone": f"(68) 9999{i}-0000",
                "company": f"Fazenda Avaliadora {i+1}"
            }
            
            success, response = self.run_test(
                f"Create Evaluator {i+1}",
                "POST",
                "register", 
                200,
                data=employer_data
            )
            
            if success and 'token' in response:
                employer_tokens.append(response['token'])
            else:
                print(f"❌ Failed to create evaluator {i+1}")
                return False
        
        print(f"✅ Created {len(employer_tokens)} evaluator accounts")
        
        # Test Achievement Logic for Sangrador
        print(f"\n--- Testing Achievement Logic for Sangrador ---")
        
        # Initial state - should have only 'welcome'
        success, response = self.run_test(
            "Get Initial Sangrador Stats",
            "GET",
            f"professional-stats/{self.professional_sangrador_id}",
            200,
            token=employer_tokens[0]
        )
        
        if success:
            initial_achievements = response.get('achievements', [])
            print(f"   Initial achievements: {initial_achievements}")
            
            if 'welcome' not in initial_achievements:
                print("❌ Professional should start with 'welcome' achievement")
                return False
        
        # Give first rating → should gain 'first_rating'
        success, response = self.run_test(
            "Give First Rating (5 stars)",
            "POST",
            f"rate-professional?professional_id={self.professional_sangrador_id}&rating=5",
            200,
            token=employer_tokens[0]
        )
        
        if not success:
            return False
            
        # Check for first_rating achievement
        success, response = self.run_test(
            "Check First Rating Achievement",
            "GET",
            f"professional-stats/{self.professional_sangrador_id}",
            200,
            token=employer_tokens[0]
        )
        
        if success:
            achievements = response.get('achievements', [])
            print(f"   After 1 rating: {achievements}")
            
            if 'first_rating' not in achievements:
                print("❌ Should have gained 'first_rating' achievement")
                return False
            else:
                print("✅ Gained 'first_rating' achievement")
        
        # Give 4 more ratings → should gain 'active_professional' (5 total)
        for i in range(1, 5):
            rating = 5 if i < 3 else 4  # Mix of 5 and 4 star ratings
            success, response = self.run_test(
                f"Give Rating {i+1} ({rating} stars)",
                "POST",
                f"rate-professional?professional_id={self.professional_sangrador_id}&rating={rating}",
                200,
                token=employer_tokens[i]
            )
            
            if not success:
                return False
        
        # Check for active_professional achievement (5+ ratings)
        success, response = self.run_test(
            "Check Active Professional Achievement",
            "GET",
            f"professional-stats/{self.professional_sangrador_id}",
            200,
            token=employer_tokens[0]
        )
        
        if success:
            achievements = response.get('achievements', [])
            stats = response.get('stats', {})
            print(f"   After 5 ratings: {achievements}")
            print(f"   Stats: {stats}")
            
            if 'active_professional' not in achievements:
                print("❌ Should have gained 'active_professional' achievement")
                return False
            else:
                print("✅ Gained 'active_professional' achievement")
                
            # Check if high_rated achievement was gained (4.5+ average)
            avg_rating = stats.get('average_rating', 0)
            if avg_rating >= 4.5 and 'high_rated' not in achievements:
                print("❌ Should have gained 'high_rated' achievement with 4.5+ average")
                return False
            elif avg_rating >= 4.5:
                print("✅ Gained 'high_rated' achievement")
        
        # Test specialized achievement for sangrador
        # Need 10+ ratings with 4.5+ average for expert_sangrador
        print(f"\n--- Testing Specialized Achievements ---")
        
        # Create more evaluators for additional ratings
        additional_tokens = []
        for i in range(5, 12):  # Create 7 more evaluators
            employer_data = {
                "email": f"avaliador{i}{timestamp}@fazenda.com",
                "password": "teste123", 
                "name": f"Avaliador {i+1}",
                "user_type": "employer",
                "phone": f"(68) 9999{i}-0000",
                "company": f"Fazenda Avaliadora {i+1}"
            }
            
            success, response = self.run_test(
                f"Create Additional Evaluator {i+1}",
                "POST",
                "register",
                200,
                data=employer_data
            )
            
            if success and 'token' in response:
                additional_tokens.append(response['token'])
        
        # Give additional high ratings to reach 10+ with good average
        for i, token in enumerate(additional_tokens):
            rating = 5  # All 5-star ratings
            success, response = self.run_test(
                f"Give Additional Rating {i+6} (5 stars)",
                "POST",
                f"rate-professional?professional_id={self.professional_sangrador_id}&rating={rating}",
                200,
                token=token
            )
            
            if not success:
                print(f"❌ Failed to give additional rating {i+6}")
                # Continue with other ratings
        
        # Check final achievements
        success, response = self.run_test(
            "Check Final Sangrador Achievements",
            "GET",
            f"professional-stats/{self.professional_sangrador_id}",
            200,
            token=employer_tokens[0]
        )
        
        if success:
            achievements = response.get('achievements', [])
            stats = response.get('stats', {})
            print(f"   Final achievements: {achievements}")
            print(f"   Final stats: {stats}")
            
            total_ratings = stats.get('total_ratings', 0)
            avg_rating = stats.get('average_rating', 0)
            
            # Check for experienced_pro (10+ ratings with 4.0+ average)
            if total_ratings >= 10 and avg_rating >= 4.0:
                if 'experienced_pro' not in achievements:
                    print("❌ Should have gained 'experienced_pro' achievement")
                    return False
                else:
                    print("✅ Gained 'experienced_pro' achievement")
            
            # Check for expert_sangrador (sangrador specialization + high rating)
            if avg_rating >= 4.5 and total_ratings >= 10:
                if 'expert_sangrador' not in achievements:
                    print("❌ Should have gained 'expert_sangrador' achievement")
                    return False
                else:
                    print("✅ Gained 'expert_sangrador' achievement")
        
        return True

    def test_subscription_plan_integration(self):
        """Test integration with subscription plans"""
        print("\n💳 TESTING SUBSCRIPTION PLAN INTEGRATION")
        print("=" * 60)
        
        plan_tests = [
            {
                "name": "Basic Plan",
                "token": self.employer_basic_token,
                "expected_plan": "emp_basic",
                "should_have_rating_filter": False,
                "should_have_achievement_filter": False,
                "should_have_detailed_stats": False
            },
            {
                "name": "Professional Plan", 
                "token": self.employer_professional_token,
                "expected_plan": "emp_professional",
                "should_have_rating_filter": True,
                "should_have_achievement_filter": False,
                "should_have_detailed_stats": False
            },
            {
                "name": "Premium Plan",
                "token": self.employer_premium_token, 
                "expected_plan": "emp_premium",
                "should_have_rating_filter": True,
                "should_have_achievement_filter": True,
                "should_have_detailed_stats": True
            },
            {
                "name": "Enterprise Plan",
                "token": self.employer_enterprise_token,
                "expected_plan": "emp_enterprise", 
                "should_have_rating_filter": True,
                "should_have_achievement_filter": True,
                "should_have_detailed_stats": True
            }
        ]
        
        for test in plan_tests:
            if not test["token"]:
                print(f"❌ Missing token for {test['name']}")
                continue
                
            print(f"\n--- Testing {test['name']} ---")
            
            # Test professionals search with filters
            success, response = self.run_test(
                f"{test['name']} - Professionals Search",
                "GET",
                "professionals?min_rating=4.0&achievement_filter=high_rated",
                200,
                token=test["token"]
            )
            
            if success:
                filters = response.get('filters_available', {})
                plan_info = response.get('plan_info', {})
                professionals = response.get('professionals', [])
                
                # Verify plan detection
                current_plan = plan_info.get('current_plan', '')
                if current_plan != test['expected_plan']:
                    print(f"❌ Expected plan {test['expected_plan']}, got {current_plan}")
                    return False
                else:
                    print(f"✅ Correct plan detected: {current_plan}")
                
                # Verify filter availability
                rating_filter = filters.get('rating_filter', False)
                achievement_filter = filters.get('achievement_filter', False)
                detailed_stats = filters.get('detailed_stats', False)
                
                if rating_filter != test['should_have_rating_filter']:
                    print(f"❌ Rating filter access incorrect: expected {test['should_have_rating_filter']}, got {rating_filter}")
                    return False
                    
                if achievement_filter != test['should_have_achievement_filter']:
                    print(f"❌ Achievement filter access incorrect: expected {test['should_have_achievement_filter']}, got {achievement_filter}")
                    return False
                    
                if detailed_stats != test['should_have_detailed_stats']:
                    print(f"❌ Detailed stats access incorrect: expected {test['should_have_detailed_stats']}, got {detailed_stats}")
                    return False
                
                print(f"✅ Filter access correct:")
                print(f"   Rating filter: {rating_filter}")
                print(f"   Achievement filter: {achievement_filter}")
                print(f"   Detailed stats: {detailed_stats}")
                
                # Verify upgrade message for basic plan
                if test['name'] == 'Basic Plan':
                    upgrade_msg = plan_info.get('upgrade_message')
                    if not upgrade_msg or 'Premium' not in upgrade_msg:
                        print(f"❌ Missing or incorrect upgrade message for basic plan")
                        return False
                    else:
                        print(f"✅ Upgrade message present: {upgrade_msg}")
                
                # Verify professional data includes appropriate fields based on plan
                if len(professionals) > 0:
                    prof = professionals[0]
                    has_avg_rating = 'average_rating' in prof
                    has_total_ratings = 'total_ratings' in prof
                    
                    if test['should_have_detailed_stats']:
                        if not has_avg_rating or not has_total_ratings:
                            print(f"❌ Premium plan should include detailed rating data")
                            return False
                        else:
                            print(f"✅ Detailed rating data included for premium plan")
                    elif test['name'] == 'Professional Plan':
                        if not has_avg_rating:
                            print(f"❌ Professional plan should include average rating")
                            return False
                        else:
                            print(f"✅ Average rating included for professional plan")
        
        return True

    def test_brazilian_data_validation(self):
        """Test with realistic Brazilian heveicultura data"""
        print("\n🇧🇷 TESTING BRAZILIAN DATA VALIDATION")
        print("=" * 60)
        
        # Create Brazilian professionals with realistic data
        timestamp = datetime.now().strftime('%H%M%S')
        
        brazilian_professionals = [
            {
                "name": "José da Silva Borges",
                "email": f"jose.sangrador{timestamp}@acre.com.br",
                "specialization": "sangrador",
                "experience_years": 15,
                "phone": "(68) 99876-5432",
                "location": "Rio Branco, Acre"
            },
            {
                "name": "Maria das Graças Santos",
                "email": f"maria.gerente{timestamp}@rondonia.com.br", 
                "specialization": "gerente",
                "experience_years": 20,
                "phone": "(69) 98765-4321",
                "location": "Porto Velho, Rondônia"
            },
            {
                "name": "Dr. Carlos Eduardo Mendes",
                "email": f"carlos.agronomo{timestamp}@amazonas.com.br",
                "specialization": "agronomo",
                "experience_years": 25,
                "phone": "(92) 97654-3210", 
                "location": "Manaus, Amazonas"
            }
        ]
        
        brazilian_tokens = []
        brazilian_ids = []
        
        # Register Brazilian professionals
        for prof in brazilian_professionals:
            prof_data = {
                "email": prof["email"],
                "password": "brasil123",
                "name": prof["name"],
                "user_type": "professional",
                "phone": prof["phone"],
                "experience_years": prof["experience_years"],
                "specialization": prof["specialization"]
            }
            
            success, response = self.run_test(
                f"Register Brazilian Professional - {prof['name']}",
                "POST",
                "register",
                200,
                data=prof_data
            )
            
            if success and 'token' in response:
                brazilian_tokens.append(response['token'])
                brazilian_ids.append(response['user']['id'])
                print(f"✅ {prof['name']} registered as {prof['specialization']}")
            else:
                print(f"❌ Failed to register {prof['name']}")
                return False
        
        # Create Brazilian employer for ratings
        employer_data = {
            "email": f"fazenda.brasil{timestamp}@heveicultura.com.br",
            "password": "brasil123",
            "name": "Fazenda São José da Heveicultura",
            "user_type": "employer",
            "phone": "(68) 99999-8888",
            "company": "Fazenda São José Ltda - Heveicultura Sustentável"
        }
        
        success, response = self.run_test(
            "Register Brazilian Employer",
            "POST",
            "register",
            200,
            data=employer_data
        )
        
        if not success or 'token' not in response:
            print("❌ Failed to register Brazilian employer")
            return False
            
        brazilian_employer_token = response['token']
        print("✅ Brazilian employer registered")
        
        # Test rating system with Brazilian context
        ratings_data = [
            {"professional_idx": 0, "rating": 5, "context": "Excelente sangrador, muito experiente"},
            {"professional_idx": 0, "rating": 4, "context": "Bom trabalho na sangria matinal"},
            {"professional_idx": 1, "rating": 5, "context": "Gerente muito competente, organiza bem a equipe"},
            {"professional_idx": 1, "rating": 5, "context": "Excelente gestão da propriedade"},
            {"professional_idx": 2, "rating": 4, "context": "Agrônomo com bom conhecimento técnico"},
            {"professional_idx": 2, "rating": 5, "context": "Orientações técnicas muito úteis"}
        ]
        
        for rating_data in ratings_data:
            prof_id = brazilian_ids[rating_data["professional_idx"]]
            rating = rating_data["rating"]
            
            success, response = self.run_test(
                f"Rate Brazilian Professional ({rating} stars)",
                "POST",
                f"rate-professional?professional_id={prof_id}&rating={rating}",
                200,
                token=brazilian_employer_token
            )
            
            if not success:
                print(f"❌ Failed to rate professional")
                return False
        
        # Test search with Brazilian specializations
        specializations = ["sangrador", "gerente", "agronomo"]
        
        for spec in specializations:
            success, response = self.run_test(
                f"Search Brazilian Professionals - {spec}",
                "GET",
                f"professionals?specialization={spec}",
                200,
                token=brazilian_employer_token
            )
            
            if success:
                professionals = response.get('professionals', [])
                brazilian_count = 0
                
                for prof in professionals:
                    if prof.get('specialization') == spec:
                        brazilian_count += 1
                        
                print(f"✅ Found {brazilian_count} Brazilian {spec} professionals")
            else:
                return False
        
        # Test achievement system with Brazilian professionals
        for i, prof_id in enumerate(brazilian_ids):
            success, response = self.run_test(
                f"Check Brazilian Professional Achievements - {brazilian_professionals[i]['name']}",
                "GET",
                f"professional-stats/{prof_id}",
                200,
                token=brazilian_employer_token
            )
            
            if success:
                achievements = response.get('achievements', [])
                stats = response.get('stats', {})
                specialization = response.get('specialization', '')
                
                print(f"✅ {brazilian_professionals[i]['name']} ({specialization}):")
                print(f"   Achievements: {achievements}")
                print(f"   Stats: {stats}")
                
                # Verify appropriate achievements based on ratings and specialization
                if stats.get('total_ratings', 0) >= 1 and 'first_rating' not in achievements:
                    print(f"❌ Should have 'first_rating' achievement")
                    return False
                    
                # Check specialized achievements
                avg_rating = stats.get('average_rating', 0)
                total_ratings = stats.get('total_ratings', 0)
                
                # Check specialized achievements based on backend logic
                if specialization == 'sangrador' and avg_rating >= 4.5 and total_ratings >= 10:
                    # Backend requires 10+ ratings for expert_sangrador
                    if 'expert_sangrador' not in achievements:
                        print(f"ℹ️  Sangrador needs 10+ ratings for 'expert_sangrador' achievement (has {total_ratings})")
                        
                elif specialization == 'gerente' and avg_rating >= 4.3 and total_ratings >= 5:
                    # Backend requires 5+ ratings for farm_manager
                    if 'farm_manager' not in achievements:
                        print(f"ℹ️  Gerente needs 5+ ratings for 'farm_manager' achievement (has {total_ratings})")
                        
                elif specialization == 'agronomo' and avg_rating >= 4.2 and total_ratings >= 3:
                    # Backend requires 3+ ratings for certified_agronomist
                    if 'certified_agronomist' not in achievements:
                        print(f"ℹ️  Agrônomo needs 3+ ratings for 'certified_agronomist' achievement (has {total_ratings})")
                
                # For testing purposes, let's verify the achievements that should be present
                if total_ratings >= 1 and 'first_rating' not in achievements:
                    print(f"❌ Should have 'first_rating' achievement with {total_ratings} ratings")
                    return False
                    
                if avg_rating >= 4.5 and 'high_rated' not in achievements:
                    print(f"❌ Should have 'high_rated' achievement with {avg_rating} average rating")
                    return False
            else:
                return False
        
        print("✅ Brazilian data validation completed successfully")
        return True

    def run_all_tests(self):
        """Run all achievement system tests"""
        print("🚀 STARTING HEVEA TALENT ACHIEVEMENTS SYSTEM TESTING...")
        print("=" * 80)
        
        test_sequence = [
            ("🔧 Create Test Users", self.create_test_users),
            ("🏆 Achievement Definitions Endpoint", self.test_achievement_definitions_endpoint),
            ("⭐ Rate Professional Endpoint", self.test_rate_professional_endpoint),
            ("📊 Professional Stats Endpoint", self.test_professional_stats_endpoint),
            ("🔍 Professionals Search - Basic", self.test_professionals_search_basic),
            ("🔍 Professionals Search - By Specialization", self.test_professionals_search_by_specialization),
            ("💎 Professionals Search - Premium Features", self.test_professionals_search_premium_features),
            ("🤖 Automatic Achievements Logic", self.test_automatic_achievements_logic),
            ("💳 Subscription Plan Integration", self.test_subscription_plan_integration),
            ("🇧🇷 Brazilian Data Validation", self.test_brazilian_data_validation)
        ]
        
        failed_tests = []
        
        for test_name, test_func in test_sequence:
            print(f"\n{'='*20} {test_name} {'='*20}")
            try:
                if not test_func():
                    failed_tests.append(test_name)
                    print(f"❌ {test_name} FAILED")
                else:
                    print(f"✅ {test_name} PASSED")
            except Exception as e:
                failed_tests.append(test_name)
                print(f"❌ {test_name} FAILED with exception: {str(e)}")
        
        # Print final results
        print(f"\n{'='*80}")
        print(f"📊 ACHIEVEMENTS SYSTEM TEST RESULTS")
        print(f"{'='*80}")
        print(f"Total API calls: {self.tests_run}")
        print(f"Successful calls: {self.tests_passed}")
        print(f"Failed calls: {self.tests_run - self.tests_passed}")
        print(f"Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if failed_tests:
            print(f"\n❌ Failed test categories:")
            for test in failed_tests:
                print(f"   - {test}")
            return False
        else:
            print(f"\n✅ All achievements system tests passed!")
            return True

def main():
    tester = HeveaTalentAchievementsAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())