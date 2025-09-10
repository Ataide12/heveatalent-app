import requests
import sys
from datetime import datetime
import json

class SubscriptionSystemTester:
    def __init__(self, base_url="https://heveatalent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.professional_token = None
        self.employer_token = None
        self.professional_user = None
        self.employer_user = None
        self.tests_run = 0
        self.tests_passed = 0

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
                    elif isinstance(response_data, list) and len(response_data) > 0:
                        print(f"   Response: Found {len(response_data)} items")
                        if len(response_data) <= 5:
                            for i, item in enumerate(response_data):
                                print(f"     Item {i+1}: {item.get('name', item.get('id', 'Unknown'))}")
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
        """Create test users for subscription testing"""
        timestamp = datetime.now().strftime('%H%M%S')
        
        # Create professional user
        professional_data = {
            "email": f"profissional{timestamp}@teste.com",
            "password": "teste123",
            "name": "Maria Santos Silva",
            "user_type": "professional",
            "phone": "(11) 98765-4321",
            "experience_years": 8,
            "specialization": "Sangrador especializado em heveicultura"
        }
        
        success, response = self.run_test(
            "Create Professional User",
            "POST",
            "register",
            200,
            data=professional_data
        )
        
        if success and 'token' in response:
            self.professional_token = response['token']
            self.professional_user = response['user']
            print(f"   Professional ID: {self.professional_user['id']}")
        else:
            return False
            
        # Create employer user
        employer_data = {
            "email": f"proprietario{timestamp}@teste.com",
            "password": "teste123",
            "name": "João Silva Proprietário",
            "user_type": "employer",
            "phone": "(11) 99999-9999",
            "company": "Fazenda São José Ltda"
        }
        
        success, response = self.run_test(
            "Create Employer User",
            "POST",
            "register",
            200,
            data=employer_data
        )
        
        if success and 'token' in response:
            self.employer_token = response['token']
            self.employer_user = response['user']
            print(f"   Employer ID: {self.employer_user['id']}")
            return True
        else:
            return False

    def test_get_all_subscription_plans(self):
        """Test GET /api/subscription-plans (sem parâmetro - retorna todos)"""
        success, response = self.run_test(
            "Get All Subscription Plans",
            "GET",
            "subscription-plans",
            200
        )
        
        if success:
            # Should return both professional and employer plans
            if isinstance(response, dict):
                professional_plans = response.get('professional_plans', [])
                employer_plans = response.get('employer_plans', [])
                
                print(f"   Professional Plans: {len(professional_plans)}")
                print(f"   Employer Plans: {len(employer_plans)}")
                
                # Verify structure
                if len(professional_plans) >= 2 and len(employer_plans) >= 4:
                    return True
                else:
                    print(f"   ❌ Expected at least 2 professional and 4 employer plans")
                    return False
            else:
                print(f"   ❌ Expected dict with professional_plans and employer_plans")
                return False
        return False

    def test_get_professional_plans(self):
        """Test GET /api/subscription-plans?user_type=professional"""
        success, response = self.run_test(
            "Get Professional Plans Only",
            "GET",
            "subscription-plans?user_type=professional",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} professional plans")
            
            # Verify expected professional plans
            plan_ids = [plan.get('id') for plan in response]
            expected_plans = ['prof_free', 'prof_premium']
            
            for expected_plan in expected_plans:
                if expected_plan not in plan_ids:
                    print(f"   ❌ Missing expected plan: {expected_plan}")
                    return False
                    
            # Verify prof_free plan structure
            prof_free = next((p for p in response if p.get('id') == 'prof_free'), None)
            if prof_free:
                print(f"   prof_free: {prof_free.get('name')} - R$ {prof_free.get('price_monthly')}/mês")
                if prof_free.get('price_monthly') != 0.0:
                    print(f"   ❌ prof_free should be free (R$ 0.00)")
                    return False
                    
            # Verify prof_premium plan structure
            prof_premium = next((p for p in response if p.get('id') == 'prof_premium'), None)
            if prof_premium:
                print(f"   prof_premium: {prof_premium.get('name')} - R$ {prof_premium.get('price_monthly')}/mês (R$ {prof_premium.get('price_yearly')}/ano)")
                if prof_premium.get('price_monthly') != 9.90 or prof_premium.get('price_yearly') != 99.90:
                    print(f"   ❌ prof_premium pricing incorrect: expected R$ 9.90/mês, R$ 99.90/ano")
                    return False
                    
            return True
        return False

    def test_get_employer_plans(self):
        """Test GET /api/subscription-plans?user_type=employer"""
        success, response = self.run_test(
            "Get Employer Plans Only",
            "GET",
            "subscription-plans?user_type=employer",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} employer plans")
            
            # Verify expected employer plans
            plan_ids = [plan.get('id') for plan in response]
            expected_plans = ['emp_basic', 'emp_professional', 'emp_premium', 'emp_enterprise']
            
            for expected_plan in expected_plans:
                if expected_plan not in plan_ids:
                    print(f"   ❌ Missing expected plan: {expected_plan}")
                    return False
                    
            # Verify pricing structure and 16% annual discount
            pricing_tests = [
                ('emp_basic', 0.0, 0.0),
                ('emp_professional', 29.90, 299.90),
                ('emp_premium', 59.90, 599.90),
                ('emp_enterprise', 149.90, 1499.90)
            ]
            
            for plan_id, expected_monthly, expected_yearly in pricing_tests:
                plan = next((p for p in response if p.get('id') == plan_id), None)
                if plan:
                    monthly = plan.get('price_monthly')
                    yearly = plan.get('price_yearly')
                    
                    print(f"   {plan_id}: R$ {monthly}/mês, R$ {yearly}/ano")
                    
                    if monthly != expected_monthly or yearly != expected_yearly:
                        print(f"   ❌ {plan_id} pricing incorrect: expected R$ {expected_monthly}/mês, R$ {expected_yearly}/ano")
                        return False
                        
                    # Verify 16% annual discount for paid plans
                    if expected_monthly > 0:
                        expected_annual_full = expected_monthly * 12
                        discount_amount = expected_annual_full - expected_yearly
                        discount_percentage = (discount_amount / expected_annual_full) * 100
                        
                        if abs(discount_percentage - 16.0) > 0.1:  # Allow small floating point differences
                            print(f"   ❌ {plan_id} annual discount incorrect: expected 16%, got {discount_percentage:.1f}%")
                            return False
                        else:
                            print(f"   ✅ {plan_id} annual discount: {discount_percentage:.1f}% (R$ {discount_amount:.2f} savings)")
                            
            return True
        return False

    def test_subscribe_professional_free_plan(self):
        """Test POST /api/subscribe/prof_free - should activate immediately"""
        success, response = self.run_test(
            "Subscribe to Professional Free Plan",
            "POST",
            "subscribe/prof_free?billing_cycle=monthly",
            200,
            token=self.professional_token
        )
        
        if success:
            # Should activate immediately for free plan
            if response.get('message') and 'ativado' in response.get('message', '').lower():
                subscription = response.get('subscription')
                if subscription and subscription.get('status') == 'active':
                    print(f"   ✅ Free plan activated immediately")
                    print(f"   Status: {subscription.get('status')}")
                    print(f"   Plan ID: {subscription.get('plan_id')}")
                    return True
                else:
                    print(f"   ❌ Subscription not active: {subscription}")
                    return False
            else:
                print(f"   ❌ Unexpected response for free plan: {response}")
                return False
        return False

    def test_subscribe_professional_premium_plan(self):
        """Test POST /api/subscribe/prof_premium - should require payment"""
        success, response = self.run_test(
            "Subscribe to Professional Premium Plan (Monthly)",
            "POST",
            "subscribe/prof_premium?billing_cycle=monthly",
            200,
            token=self.professional_token
        )
        
        if success:
            # Should require payment for paid plan
            if response.get('requires_payment') == True:
                print(f"   ✅ Premium plan requires payment as expected")
                print(f"   Price: R$ {response.get('payment_amount')}")
                print(f"   Billing Cycle: {response.get('billing_cycle')}")
                return True
            else:
                print(f"   ❌ Premium plan should require payment: {response}")
                return False
        return False

    def test_subscribe_employer_basic_free_plan(self):
        """Test POST /api/subscribe/emp_basic - should activate immediately"""
        success, response = self.run_test(
            "Subscribe to Employer Basic Free Plan",
            "POST",
            "subscribe/emp_basic?billing_cycle=monthly",
            200,
            token=self.employer_token
        )
        
        if success:
            # Should activate immediately for free plan
            if response.get('message') and 'ativado' in response.get('message', '').lower():
                subscription = response.get('subscription')
                if subscription and subscription.get('status') == 'active':
                    print(f"   ✅ Basic free plan activated immediately")
                    print(f"   Status: {subscription.get('status')}")
                    print(f"   Plan ID: {subscription.get('plan_id')}")
                    return True
                else:
                    print(f"   ❌ Subscription not active: {subscription}")
                    return False
            else:
                print(f"   ❌ Unexpected response for free plan: {response}")
                return False
        return False

    def test_subscribe_employer_professional_plan_yearly(self):
        """Test POST /api/subscribe/emp_professional with yearly billing - should show 16% discount"""
        success, response = self.run_test(
            "Subscribe to Employer Professional Plan (Yearly)",
            "POST",
            "subscribe/emp_professional?billing_cycle=yearly",
            200,
            token=self.employer_token
        )
        
        if success:
            # Should require payment and show discount
            if response.get('requires_payment') == True:
                price = response.get('payment_amount')
                discount_message = response.get('discount_message')
                
                print(f"   ✅ Professional plan requires payment: R$ {price}")
                print(f"   Discount Message: {discount_message}")
                
                # Verify yearly price and discount
                if price == 299.90:
                    print(f"   ✅ Yearly price correct: R$ {price}")
                    if discount_message and 'R$ 59.00' in discount_message:  # 29.90 * 12 - 299.90 = 59.00
                        print(f"   ✅ 16% annual discount calculated correctly")
                        return True
                    else:
                        print(f"   ❌ Discount message incorrect: {discount_message}")
                        return False
                else:
                    print(f"   ❌ Yearly price incorrect: expected R$ 299.90, got R$ {price}")
                    return False
            else:
                print(f"   ❌ Professional plan should require payment: {response}")
                return False
        return False

    def test_get_my_subscription_professional(self):
        """Test GET /api/my-subscription for professional user"""
        success, response = self.run_test(
            "Get Professional User Subscription",
            "GET",
            "my-subscription",
            200,
            token=self.professional_token
        )
        
        if success:
            # Should return subscription based on user_type
            user_type = response.get('user_type')
            plan_id = response.get('plan_id')
            
            print(f"   User Type: {user_type}")
            print(f"   Plan ID: {plan_id}")
            print(f"   Status: {response.get('status')}")
            
            if user_type == 'professional' and plan_id == 'prof_free':
                limits = response.get('limits', {})
                print(f"   Limits: {limits}")
                
                # Verify professional limits
                if limits.get('properties') == -1 and limits.get('job_applications') == -1:
                    print(f"   ✅ Professional limits correct (unlimited)")
                    return True
                else:
                    print(f"   ❌ Professional limits incorrect: {limits}")
                    return False
            else:
                print(f"   ❌ Expected professional user with prof_free plan")
                return False
        return False

    def test_get_my_subscription_employer(self):
        """Test GET /api/my-subscription for employer user"""
        success, response = self.run_test(
            "Get Employer User Subscription",
            "GET",
            "my-subscription",
            200,
            token=self.employer_token
        )
        
        if success:
            # Should return subscription based on user_type
            user_type = response.get('user_type')
            plan_id = response.get('plan_id')
            
            print(f"   User Type: {user_type}")
            print(f"   Plan ID: {plan_id}")
            print(f"   Status: {response.get('status')}")
            
            if user_type == 'employer' and plan_id == 'emp_basic':
                limits = response.get('limits', {})
                print(f"   Limits: {limits}")
                
                # Verify employer basic limits
                expected_limits = {
                    'properties': 1,
                    'job_postings_month': 2,
                    'featured_listings': 0,
                    'marketplace_items': 5
                }
                
                for key, expected_value in expected_limits.items():
                    if limits.get(key) != expected_value:
                        print(f"   ❌ Limit {key} incorrect: expected {expected_value}, got {limits.get(key)}")
                        return False
                        
                print(f"   ✅ Employer basic limits correct")
                return True
            else:
                print(f"   ❌ Expected employer user with emp_basic plan")
                return False
        return False

    def test_check_plan_limits_create_property(self):
        """Test GET /api/check-plan-limits/create_property"""
        success, response = self.run_test(
            "Check Plan Limits - Create Property (Professional)",
            "GET",
            "check-plan-limits/create_property",
            200,
            token=self.professional_token
        )
        
        if success:
            allowed = response.get('allowed')
            message = response.get('message')
            
            print(f"   Allowed: {allowed}")
            print(f"   Message: {message}")
            
            # Professional should have unlimited properties
            if allowed == True and 'ilimitadas' in message.lower():
                print(f"   ✅ Professional has unlimited properties")
                return True
            else:
                print(f"   ❌ Professional should have unlimited properties")
                return False
        return False

    def test_check_plan_limits_create_job(self):
        """Test GET /api/check-plan-limits/create_job"""
        success, response = self.run_test(
            "Check Plan Limits - Create Job (Employer)",
            "GET",
            "check-plan-limits/create_job",
            200,
            token=self.employer_token
        )
        
        if success:
            allowed = response.get('allowed')
            message = response.get('message')
            current = response.get('current', 0)
            limit = response.get('limit', 0)
            
            print(f"   Allowed: {allowed}")
            print(f"   Message: {message}")
            print(f"   Current: {current}")
            print(f"   Limit: {limit}")
            
            # Employer basic should have 2 jobs per month limit
            if limit == 2:
                print(f"   ✅ Employer basic has correct job limit (2/month)")
                return True
            else:
                print(f"   ❌ Employer basic should have 2 jobs/month limit, got {limit}")
                return False
        return False

    def test_check_plan_limits_create_marketplace_item(self):
        """Test GET /api/check-plan-limits/create_marketplace_item"""
        success, response = self.run_test(
            "Check Plan Limits - Create Marketplace Item (Employer)",
            "GET",
            "check-plan-limits/create_marketplace_item",
            200,
            token=self.employer_token
        )
        
        if success:
            allowed = response.get('allowed')
            message = response.get('message')
            current = response.get('current', 0)
            limit = response.get('limit', 0)
            
            print(f"   Allowed: {allowed}")
            print(f"   Message: {message}")
            print(f"   Current: {current}")
            print(f"   Limit: {limit}")
            
            # Employer basic should have 5 marketplace items limit
            if limit == 5:
                print(f"   ✅ Employer basic has correct marketplace limit (5 items)")
                return True
            else:
                print(f"   ❌ Employer basic should have 5 marketplace items limit, got {limit}")
                return False
        return False

    def test_user_type_plan_restriction(self):
        """Test that users can only subscribe to plans for their user type"""
        # Professional trying to subscribe to employer plan
        success, response = self.run_test(
            "Professional Trying Employer Plan (Should Fail)",
            "POST",
            "subscribe/emp_professional?billing_cycle=monthly",
            403,  # Should fail with 403
            token=self.professional_token
        )
        
        if not success:
            print(f"   ❌ Professional should be blocked from employer plans")
            return False
            
        # Employer trying to subscribe to professional plan
        success, response = self.run_test(
            "Employer Trying Professional Plan (Should Fail)",
            "POST",
            "subscribe/prof_premium?billing_cycle=monthly",
            403,  # Should fail with 403
            token=self.employer_token
        )
        
        if success:
            print(f"   ✅ User type restrictions working correctly")
            return True
        else:
            print(f"   ❌ Employer should be blocked from professional plans")
            return False

    def test_subscription_plan_features_and_limits(self):
        """Test that subscription plans have correct features and limits structure"""
        success, response = self.run_test(
            "Verify Plan Features and Limits Structure",
            "GET",
            "subscription-plans",
            200
        )
        
        if success and isinstance(response, dict):
            all_plans = response.get('professional_plans', []) + response.get('employer_plans', [])
            
            for plan in all_plans:
                plan_id = plan.get('id')
                features = plan.get('features', [])
                limits = plan.get('limits', {})
                
                print(f"   Plan {plan_id}:")
                print(f"     Features: {len(features)} items")
                print(f"     Limits: {list(limits.keys())}")
                
                # Verify required fields
                required_fields = ['id', 'name', 'user_type', 'price_monthly', 'price_yearly', 'features', 'limits', 'active']
                for field in required_fields:
                    if field not in plan:
                        print(f"     ❌ Missing required field: {field}")
                        return False
                        
                # Verify features is a list with content
                if not isinstance(features, list) or len(features) == 0:
                    print(f"     ❌ Features should be non-empty list")
                    return False
                    
                # Verify limits is a dict with content
                if not isinstance(limits, dict) or len(limits) == 0:
                    print(f"     ❌ Limits should be non-empty dict")
                    return False
                    
            print(f"   ✅ All plans have correct structure")
            return True
        return False

def main():
    print("🚀 Starting Subscription System Testing...")
    print("=" * 60)
    
    tester = SubscriptionSystemTester()
    
    # Create test users first
    if not tester.create_test_users():
        print("❌ Failed to create test users")
        return 1
    
    # Test sequence for subscription system
    test_sequence = [
        # ========== SUBSCRIPTION PLAN TESTS ==========
        ("Get All Subscription Plans", tester.test_get_all_subscription_plans),
        ("Get Professional Plans Only", tester.test_get_professional_plans),
        ("Get Employer Plans Only", tester.test_get_employer_plans),
        ("Verify Plan Features and Limits Structure", tester.test_subscription_plan_features_and_limits),
        
        # ========== SUBSCRIPTION FUNCTIONALITY TESTS ==========
        ("Subscribe Professional Free Plan", tester.test_subscribe_professional_free_plan),
        ("Subscribe Professional Premium Plan", tester.test_subscribe_professional_premium_plan),
        ("Subscribe Employer Basic Free Plan", tester.test_subscribe_employer_basic_free_plan),
        ("Subscribe Employer Professional Plan (Yearly)", tester.test_subscribe_employer_professional_plan_yearly),
        
        # ========== USER SUBSCRIPTION TESTS ==========
        ("Get Professional User Subscription", tester.test_get_my_subscription_professional),
        ("Get Employer User Subscription", tester.test_get_my_subscription_employer),
        
        # ========== PLAN LIMITS VALIDATION TESTS ==========
        ("Check Plan Limits - Create Property", tester.test_check_plan_limits_create_property),
        ("Check Plan Limits - Create Job", tester.test_check_plan_limits_create_job),
        ("Check Plan Limits - Create Marketplace Item", tester.test_check_plan_limits_create_marketplace_item),
        
        # ========== SECURITY AND VALIDATION TESTS ==========
        ("User Type Plan Restriction", tester.test_user_type_plan_restriction),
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
    print(f"\n{'='*60}")
    print(f"📊 SUBSCRIPTION SYSTEM TEST RESULTS")
    print(f"{'='*60}")
    print(f"Total API calls: {tester.tests_run}")
    print(f"Successful calls: {tester.tests_passed}")
    print(f"Failed calls: {tester.tests_run - tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if failed_tests:
        print(f"\n❌ Failed test categories:")
        for test in failed_tests:
            print(f"   - {test}")
        return 1
    else:
        print(f"\n✅ All subscription system tests passed!")
        return 0

if __name__ == "__main__":
    sys.exit(main())