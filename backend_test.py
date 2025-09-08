import requests
import sys
from datetime import datetime
import json

class HeveaTalentAPITester:
    def __init__(self, base_url="https://agri-talent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.employer_token = None
        self.professional_token = None
        self.employer_user = None
        self.professional_user = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_job_id = None
        self.created_offer_id = None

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

    def test_employer_registration(self):
        """Test employer registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        employer_data = {
            "email": f"fazenda{timestamp}@teste.com",
            "password": "teste123",
            "name": "João Silva",
            "user_type": "employer",
            "phone": "(11) 99999-9999",
            "company": "Fazenda São José"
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
            print(f"   Employer ID: {self.employer_user['id']}")
            return True
        return False

    def test_professional_registration(self):
        """Test professional registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        professional_data = {
            "email": f"sangrador{timestamp}@teste.com",
            "password": "teste123",
            "name": "Maria Santos",
            "user_type": "professional",
            "phone": "(11) 88888-8888",
            "experience_years": 5,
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
            print(f"   Professional ID: {self.professional_user['id']}")
            return True
        return False

    def test_login(self):
        """Test login functionality"""
        if not self.employer_user:
            return False
            
        login_data = {
            "email": self.employer_user['email'],
            "password": "teste123"
        }
        
        success, response = self.run_test(
            "Login Test",
            "POST",
            "login",
            200,
            data=login_data
        )
        
        return success and 'token' in response

    def test_get_current_user(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User (Employer)",
            "GET",
            "me",
            200,
            token=self.employer_token
        )
        
        if success:
            success2, response2 = self.run_test(
                "Get Current User (Professional)",
                "GET",
                "me",
                200,
                token=self.professional_token
            )
            return success2
        return False

    def test_create_job_posting(self):
        """Test job posting creation by employer"""
        job_data = {
            "title": "Sangrador Experiente",
            "description": "Procuramos sangrador com experiência em heveicultura para trabalhar em nossa fazenda.",
            "location": "Acre, Brasil",
            "salary_range": "R$ 2.500 - R$ 3.500",
            "requirements": "Mínimo 3 anos de experiência, conhecimento em técnicas de sangria, disponibilidade para trabalhar em turnos.",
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
            self.created_job_id = response['id']
            print(f"   Created Job ID: {self.created_job_id}")
            return True
        return False

    def test_create_work_offer(self):
        """Test work offer creation by professional"""
        offer_data = {
            "title": "Sangrador Qualificado Disponível",
            "description": "Sangrador com 5 anos de experiência oferece serviços especializados em heveicultura.",
            "available_locations": "Acre, Rondônia, Amazonas",
            "expected_salary": "R$ 3.000",
            "skills": "Técnicas avançadas de sangria, manejo de equipamentos, conhecimento em produtividade de látex.",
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
            self.created_offer_id = response['id']
            print(f"   Created Offer ID: {self.created_offer_id}")
            return True
        return False

    def test_get_jobs(self):
        """Test getting all job postings"""
        success, response = self.run_test(
            "Get All Jobs",
            "GET",
            "jobs",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} jobs")
            return True
        return False

    def test_get_work_offers(self):
        """Test getting all work offers"""
        success, response = self.run_test(
            "Get All Work Offers",
            "GET",
            "work-offers",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} work offers")
            return True
        return False

    def test_get_my_jobs(self):
        """Test getting employer's own jobs"""
        success, response = self.run_test(
            "Get My Jobs",
            "GET",
            "my-jobs",
            200,
            token=self.employer_token
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} my jobs")
            return True
        return False

    def test_get_my_offers(self):
        """Test getting professional's own offers"""
        success, response = self.run_test(
            "Get My Offers",
            "GET",
            "my-offers",
            200,
            token=self.professional_token
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} my offers")
            return True
        return False

    def test_unauthorized_access(self):
        """Test that unauthorized access is properly blocked"""
        # Test creating job without token
        job_data = {
            "title": "Test Job",
            "description": "Test",
            "location": "Test",
            "requirements": "Test",
            "job_type": "full-time"
        }
        
        success, response = self.run_test(
            "Unauthorized Job Creation",
            "POST",
            "jobs",
            401,  # Should fail with 401
            data=job_data
        )
        
        return success  # Success means it properly returned 401

    def test_wrong_user_type_access(self):
        """Test that professionals can't create jobs and employers can't create offers"""
        # Professional trying to create job
        job_data = {
            "title": "Test Job",
            "description": "Test",
            "location": "Test",
            "requirements": "Test",
            "job_type": "full-time"
        }
        
        success1, response1 = self.run_test(
            "Professional Creating Job (Should Fail)",
            "POST",
            "jobs",
            403,  # Should fail with 403
            data=job_data,
            token=self.professional_token
        )
        
        # Employer trying to create work offer
        offer_data = {
            "title": "Test Offer",
            "description": "Test",
            "available_locations": "Test",
            "skills": "Test",
            "availability": "immediate"
        }
        
        success2, response2 = self.run_test(
            "Employer Creating Work Offer (Should Fail)",
            "POST",
            "work-offers",
            403,  # Should fail with 403
            data=offer_data,
            token=self.employer_token
        )
        
        return success1 and success2

def main():
    print("🚀 Starting HeveaTalent API Testing...")
    print("=" * 60)
    
    tester = HeveaTalentAPITester()
    
    # Test sequence
    test_sequence = [
        ("Employer Registration", tester.test_employer_registration),
        ("Professional Registration", tester.test_professional_registration),
        ("Login Functionality", tester.test_login),
        ("Get Current User", tester.test_get_current_user),
        ("Create Job Posting", tester.test_create_job_posting),
        ("Create Work Offer", tester.test_create_work_offer),
        ("Get All Jobs", tester.test_get_jobs),
        ("Get All Work Offers", tester.test_get_work_offers),
        ("Get My Jobs", tester.test_get_my_jobs),
        ("Get My Offers", tester.test_get_my_offers),
        ("Unauthorized Access", tester.test_unauthorized_access),
        ("Wrong User Type Access", tester.test_wrong_user_type_access),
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
    print(f"📊 FINAL RESULTS")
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
        print(f"\n✅ All tests passed!")
        return 0

if __name__ == "__main__":
    sys.exit(main())