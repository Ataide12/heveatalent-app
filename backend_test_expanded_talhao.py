import requests
import sys
from datetime import datetime
import json

class ExpandedTalhaoLoteAPITester:
    def __init__(self, base_url="https://heveatalent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_token = None
        self.test_user = None
        self.test_property_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_records = []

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

    def setup_test_environment(self):
        """Setup test user and property for expanded talhão/lote testing"""
        print("\n🔧 SETTING UP TEST ENVIRONMENT")
        print("=" * 60)
        
        # Create test user
        timestamp = datetime.now().strftime('%H%M%S')
        user_data = {
            "email": f"fazenda{timestamp}@multitalhoes.com",
            "password": "teste123",
            "name": "Fazenda Multi-Talhões",
            "user_type": "employer",
            "phone": "(69) 99999-9999",
            "company": "Fazenda Multi-Talhões Ltda"
        }
        
        success, response = self.run_test(
            "Create Test User",
            "POST",
            "register",
            200,
            data=user_data
        )
        
        if not success or 'token' not in response:
            print("❌ Failed to create test user")
            return False
            
        self.test_token = response['token']
        self.test_user = response['user']
        print(f"✅ Test User Created: {self.test_user['id']}")
        
        # Create test property as specified in review request
        property_data = {
            "name": "Fazenda Multi-Talhões",
            "location": "Rondônia, Brasil",
            "culture_age_years": 15,
            "total_area_hectares": 200.0,
            "notes": "Propriedade com múltiplos talhões para teste do sistema expandido"
        }
        
        success, response = self.run_test(
            "Create Test Property",
            "POST",
            "bleeding-properties",
            200,
            data=property_data,
            token=self.test_token
        )
        
        if not success or 'id' not in response:
            print("❌ Failed to create test property")
            return False
            
        self.test_property_id = response['id']
        print(f"✅ Test Property Created: {self.test_property_id}")
        
        return True

    def test_complete_creation_all_talhao_fields(self):
        """Test 1: Teste de Criação Completa - ALL talhão/lote fields filled"""
        print("\n🔍 TESTE 1: CRIAÇÃO COMPLETA COM TODOS OS CAMPOS DE TALHÃO/LOTE")
        print("=" * 80)
        
        # Create record with ALL talhão/lote fields as specified in review request
        complete_record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-15",
            # All activities with their respective talhão/lote fields
            "sangria": True,
            "talhao_lote_sangria": "Norte A1",
            "reposicao": 3,
            "talhao_lote_reposicao": "Sul B2", 
            "sangria_perdida": 1,
            "talhao_lote_sangria_perdida": "Leste C3",
            "fungicida": True,
            "talhao_lote_fungicida": "Oeste D4",
            "ethrel": True,
            "talhao_lote_ethrel": "Centro E5",
            # Additional fields
            "atividade_extra": "Manutenção geral dos talhões",
            "chuva_mm": 15.5,
            "producao_kg": 45.2,
            "observacoes": "Teste completo do sistema expandido de talhões/lotes"
        }
        
        success, response = self.run_test(
            "Create Complete Record with All Talhão/Lote Fields",
            "POST",
            "bleeding-records",
            200,
            data=complete_record_data,
            token=self.test_token
        )
        
        if not success or 'id' not in response:
            print("❌ Failed to create complete record")
            return False
            
        record_id = response['id']
        self.created_records.append(record_id)
        print(f"✅ Complete Record Created: {record_id}")
        
        # Verify ALL talhão/lote fields were saved correctly
        expected_fields = {
            "talhao_lote_sangria": "Norte A1",
            "talhao_lote_reposicao": "Sul B2",
            "talhao_lote_sangria_perdida": "Leste C3", 
            "talhao_lote_fungicida": "Oeste D4",
            "talhao_lote_ethrel": "Centro E5"
        }
        
        all_fields_correct = True
        for field, expected_value in expected_fields.items():
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ Field {field}: expected '{expected_value}', got '{actual_value}'")
                all_fields_correct = False
            else:
                print(f"✅ Field {field}: '{actual_value}' ✓")
        
        if not all_fields_correct:
            return False
            
        print("🎉 ALL TALHÃO/LOTE FIELDS SAVED CORRECTLY!")
        return True

    def test_specific_field_records(self):
        """Test 2: Teste de Campos Específicos - One activity per record"""
        print("\n🔍 TESTE 2: CAMPOS ESPECÍFICOS - UMA ATIVIDADE POR REGISTRO")
        print("=" * 80)
        
        # Test records as specified in review request
        test_records = [
            {
                "name": "Registro 1: Apenas Sangria",
                "date": "2025-01-16",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-16",
                    "sangria": True,
                    "talhao_lote_sangria": "Talhão A1",
                    "producao_kg": 25.0
                },
                "verify_field": "talhao_lote_sangria",
                "verify_value": "Talhão A1"
            },
            {
                "name": "Registro 2: Apenas Reposição",
                "date": "2025-01-17", 
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-17",
                    "reposicao": 2,
                    "talhao_lote_reposicao": "Talhão B2"
                },
                "verify_field": "talhao_lote_reposicao",
                "verify_value": "Talhão B2"
            },
            {
                "name": "Registro 3: Apenas Fungicida",
                "date": "2025-01-18",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-18",
                    "fungicida": True,
                    "talhao_lote_fungicida": "Talhão C3"
                },
                "verify_field": "talhao_lote_fungicida", 
                "verify_value": "Talhão C3"
            },
            {
                "name": "Registro 4: Apenas Ethrel",
                "date": "2025-01-19",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-19",
                    "ethrel": True,
                    "talhao_lote_ethrel": "Talhão D4"
                },
                "verify_field": "talhao_lote_ethrel",
                "verify_value": "Talhão D4"
            },
            {
                "name": "Registro 5: Apenas Sangria Perdida",
                "date": "2025-01-20",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-20",
                    "sangria_perdida": 2,
                    "talhao_lote_sangria_perdida": "Talhão E5"
                },
                "verify_field": "talhao_lote_sangria_perdida",
                "verify_value": "Talhão E5"
            }
        ]
        
        success_count = 0
        for test_record in test_records:
            print(f"\n--- {test_record['name']} ---")
            
            success, response = self.run_test(
                test_record['name'],
                "POST",
                "bleeding-records",
                200,
                data=test_record['data'],
                token=self.test_token
            )
            
            if success and 'id' in response:
                record_id = response['id']
                self.created_records.append(record_id)
                
                # Verify specific field
                field = test_record['verify_field']
                expected = test_record['verify_value']
                actual = response.get(field)
                
                if actual == expected:
                    print(f"✅ {field}: '{actual}' ✓")
                    success_count += 1
                else:
                    print(f"❌ {field}: expected '{expected}', got '{actual}'")
            else:
                print(f"❌ Failed to create {test_record['name']}")
        
        if success_count == len(test_records):
            print(f"\n🎉 ALL {len(test_records)} SPECIFIC FIELD TESTS PASSED!")
            return True
        else:
            print(f"\n❌ Only {success_count}/{len(test_records)} specific field tests passed")
            return False

    def test_realistic_combinations(self):
        """Test 3: Teste de Combinações Realistas"""
        print("\n🔍 TESTE 3: COMBINAÇÕES REALISTAS DE TALHÕES/LOTES")
        print("=" * 80)
        
        # Test realistic combinations as specified in review request
        combination_tests = [
            {
                "name": "Sangria + Fungicida em talhões diferentes",
                "date": "2025-01-21",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-21",
                    "sangria": True,
                    "talhao_lote_sangria": "Norte A1",
                    "fungicida": True,
                    "talhao_lote_fungicida": "Sul B1",
                    "producao_kg": 35.5,
                    "observacoes": "Sangria no norte, fungicida no sul"
                },
                "verify_fields": {
                    "talhao_lote_sangria": "Norte A1",
                    "talhao_lote_fungicida": "Sul B1"
                }
            },
            {
                "name": "Reposição + Ethrel em talhões diferentes", 
                "date": "2025-01-22",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-22",
                    "reposicao": 4,
                    "talhao_lote_reposicao": "Leste C2",
                    "ethrel": True,
                    "talhao_lote_ethrel": "Oeste D2",
                    "observacoes": "Reposição no leste, ethrel no oeste"
                },
                "verify_fields": {
                    "talhao_lote_reposicao": "Leste C2",
                    "talhao_lote_ethrel": "Oeste D2"
                }
            },
            {
                "name": "Sangria + Sangria Perdida em talhões diferentes",
                "date": "2025-01-23", 
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-23",
                    "sangria": True,
                    "talhao_lote_sangria": "Centro E1",
                    "sangria_perdida": 3,
                    "talhao_lote_sangria_perdida": "Norte A2",
                    "producao_kg": 28.7,
                    "observacoes": "Sangria no centro, perdas no norte"
                },
                "verify_fields": {
                    "talhao_lote_sangria": "Centro E1",
                    "talhao_lote_sangria_perdida": "Norte A2"
                }
            }
        ]
        
        success_count = 0
        for test in combination_tests:
            print(f"\n--- {test['name']} ---")
            
            success, response = self.run_test(
                test['name'],
                "POST", 
                "bleeding-records",
                200,
                data=test['data'],
                token=self.test_token
            )
            
            if success and 'id' in response:
                record_id = response['id']
                self.created_records.append(record_id)
                
                # Verify all specified fields
                all_correct = True
                for field, expected in test['verify_fields'].items():
                    actual = response.get(field)
                    if actual == expected:
                        print(f"✅ {field}: '{actual}' ✓")
                    else:
                        print(f"❌ {field}: expected '{expected}', got '{actual}'")
                        all_correct = False
                
                if all_correct:
                    success_count += 1
            else:
                print(f"❌ Failed to create {test['name']}")
        
        if success_count == len(combination_tests):
            print(f"\n🎉 ALL {len(combination_tests)} COMBINATION TESTS PASSED!")
            return True
        else:
            print(f"\n❌ Only {success_count}/{len(combination_tests)} combination tests passed")
            return False

    def test_specific_editing(self):
        """Test 4: Teste de Edição Específica"""
        print("\n🔍 TESTE 4: EDIÇÃO ESPECÍFICA DE CAMPOS TALHÃO/LOTE")
        print("=" * 80)
        
        # Create initial record for editing
        initial_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-24",
            "sangria": True,
            "talhao_lote_sangria": "Inicial A1",
            "reposicao": 2,
            "talhao_lote_reposicao": "Inicial B1",
            "fungicida": True,
            "talhao_lote_fungicida": "Inicial C1",
            "producao_kg": 30.0,
            "observacoes": "Registro inicial para teste de edição"
        }
        
        success, response = self.run_test(
            "Create Record for Editing Test",
            "POST",
            "bleeding-records", 
            200,
            data=initial_data,
            token=self.test_token
        )
        
        if not success or 'id' not in response:
            print("❌ Failed to create initial record for editing")
            return False
            
        record_id = response['id']
        self.created_records.append(record_id)
        print(f"✅ Initial Record Created: {record_id}")
        
        # Test 1: Update only one talhão/lote field
        update_data_1 = {
            "talhao_lote_sangria": "Atualizado Norte A2"
        }
        
        success, response = self.run_test(
            "Update Only Sangria Talhão/Lote",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=update_data_1,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to update sangria talhão/lote")
            return False
            
        # Verify update worked and other fields unchanged
        if response.get('talhao_lote_sangria') != "Atualizado Norte A2":
            print(f"❌ Sangria talhão update failed: got '{response.get('talhao_lote_sangria')}'")
            return False
            
        if (response.get('talhao_lote_reposicao') != "Inicial B1" or 
            response.get('talhao_lote_fungicida') != "Inicial C1"):
            print("❌ Other talhão fields were unexpectedly changed")
            return False
            
        print("✅ Sangria talhão updated, other fields preserved")
        
        # Test 2: Update multiple talhão/lote fields
        update_data_2 = {
            "talhao_lote_reposicao": "Atualizado Sul B2",
            "talhao_lote_fungicida": "Atualizado Leste C2",
            "ethrel": True,
            "talhao_lote_ethrel": "Novo Oeste D1"
        }
        
        success, response = self.run_test(
            "Update Multiple Talhão/Lote Fields",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=update_data_2,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to update multiple talhão/lote fields")
            return False
            
        # Verify multiple updates
        expected_updates = {
            "talhao_lote_reposicao": "Atualizado Sul B2",
            "talhao_lote_fungicida": "Atualizado Leste C2", 
            "talhao_lote_ethrel": "Novo Oeste D1"
        }
        
        all_correct = True
        for field, expected in expected_updates.items():
            actual = response.get(field)
            if actual == expected:
                print(f"✅ {field}: '{actual}' ✓")
            else:
                print(f"❌ {field}: expected '{expected}', got '{actual}'")
                all_correct = False
        
        # Verify sangria talhão remained from previous update
        if response.get('talhao_lote_sangria') != "Atualizado Norte A2":
            print(f"❌ Previous sangria talhão update was lost")
            all_correct = False
        else:
            print("✅ Previous sangria talhão update preserved")
        
        if all_correct:
            print("\n🎉 SPECIFIC EDITING TESTS PASSED!")
            return True
        else:
            print("\n❌ Specific editing tests failed")
            return False

    def test_complete_get_verification(self):
        """Test 5: Teste de GET Completo"""
        print("\n🔍 TESTE 5: VERIFICAÇÃO COMPLETA DO GET")
        print("=" * 80)
        
        # Get all records for the property
        success, response = self.run_test(
            "Get All Records with Talhão/Lote Fields",
            "GET",
            f"bleeding-records/{self.test_property_id}",
            200,
            token=self.test_token
        )
        
        if not success or not isinstance(response, list):
            print("❌ Failed to get records")
            return False
            
        print(f"✅ Retrieved {len(response)} records")
        
        # Verify that all talhão/lote fields are present in response structure
        expected_talhao_fields = [
            "talhao_lote_sangria",
            "talhao_lote_reposicao", 
            "talhao_lote_sangria_perdida",
            "talhao_lote_fungicida",
            "talhao_lote_ethrel"
        ]
        
        records_with_talhao_fields = 0
        total_field_checks = 0
        successful_field_checks = 0
        
        for record in response:
            has_any_talhao_field = False
            
            for field in expected_talhao_fields:
                total_field_checks += 1
                if field in record:
                    successful_field_checks += 1
                    if record[field] is not None:
                        has_any_talhao_field = True
                        print(f"✅ Record {record.get('date', 'unknown')}: {field} = '{record[field]}'")
            
            if has_any_talhao_field:
                records_with_talhao_fields += 1
        
        print(f"\n📊 GET VERIFICATION SUMMARY:")
        print(f"   Total records: {len(response)}")
        print(f"   Records with talhão/lote data: {records_with_talhao_fields}")
        print(f"   Field structure checks: {successful_field_checks}/{total_field_checks}")
        print(f"   Structure completeness: {(successful_field_checks/total_field_checks)*100:.1f}%")
        
        # Verify data structure is correct
        if successful_field_checks == total_field_checks:
            print("✅ All talhão/lote fields present in response structure")
        else:
            print("❌ Some talhão/lote fields missing from response structure")
            return False
        
        # Test filtering by month
        success, response_filtered = self.run_test(
            "Get Records Filtered by Month",
            "GET", 
            f"bleeding-records/{self.test_property_id}?month=2025-01",
            200,
            token=self.test_token
        )
        
        if success and isinstance(response_filtered, list):
            print(f"✅ Month filtering works: {len(response_filtered)} records for January 2025")
        else:
            print("❌ Month filtering failed")
            return False
        
        print("\n🎉 COMPLETE GET VERIFICATION PASSED!")
        return True

    def test_realistic_data_scenario(self):
        """Test with realistic data as specified in review request"""
        print("\n🔍 TESTE ESPECIAL: DADOS REALISTAS CONFORME SOLICITAÇÃO")
        print("=" * 80)
        
        # Create the exact scenario specified in review request
        realistic_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-25",
            "sangria": True,
            "talhao_lote_sangria": "Norte A1",
            "reposicao": 3,
            "talhao_lote_reposicao": "Sul B2", 
            "fungicida": True,
            "talhao_lote_fungicida": "Leste C3",
            "ethrel": False,  # Not applied
            "sangria_perdida": 1,
            "talhao_lote_sangria_perdida": "Norte A1",  # Same as sangria location
            "atividade_extra": "Manutenção dos canais de sangria no talhão Norte A1",
            "chuva_mm": 18.5,
            "producao_kg": 52.3,
            "observacoes": "Teste com dados realistas: sangria=true, talhao_lote_sangria='Norte A1', reposicao=3, talhao_lote_reposicao='Sul B2', fungicida=true, talhao_lote_fungicida='Leste C3'"
        }
        
        success, response = self.run_test(
            "Create Record with Realistic Data",
            "POST",
            "bleeding-records",
            200,
            data=realistic_data,
            token=self.test_token
        )
        
        if not success or 'id' not in response:
            print("❌ Failed to create realistic data record")
            return False
            
        record_id = response['id']
        self.created_records.append(record_id)
        print(f"✅ Realistic Data Record Created: {record_id}")
        
        # Verify all the specified realistic data
        verifications = [
            ("sangria", True),
            ("talhao_lote_sangria", "Norte A1"),
            ("reposicao", 3),
            ("talhao_lote_reposicao", "Sul B2"),
            ("fungicida", True),
            ("talhao_lote_fungicida", "Leste C3"),
            ("producao_kg", 52.3),
            ("chuva_mm", 18.5)
        ]
        
        all_verified = True
        for field, expected in verifications:
            actual = response.get(field)
            if actual == expected:
                print(f"✅ {field}: {actual} ✓")
            else:
                print(f"❌ {field}: expected {expected}, got {actual}")
                all_verified = False
        
        if all_verified:
            print("\n🎉 REALISTIC DATA SCENARIO PASSED!")
            return True
        else:
            print("\n❌ Realistic data scenario failed")
            return False

def main():
    print("🚀 Starting Expanded Talhão/Lote System Testing...")
    print("=" * 80)
    print("OBJETIVO: Validar que o sistema expandido de talhões/lotes funciona")
    print("perfeitamente para gestão detalhada por área da propriedade.")
    print("=" * 80)
    
    tester = ExpandedTalhaoLoteAPITester()
    
    # Setup test environment
    if not tester.setup_test_environment():
        print("❌ Failed to setup test environment")
        return 1
    
    # Test sequence as specified in review request
    test_sequence = [
        ("TESTE 1: Criação Completa", tester.test_complete_creation_all_talhao_fields),
        ("TESTE 2: Campos Específicos", tester.test_specific_field_records),
        ("TESTE 3: Combinações Realistas", tester.test_realistic_combinations),
        ("TESTE 4: Edição Específica", tester.test_specific_editing),
        ("TESTE 5: GET Completo", tester.test_complete_get_verification),
        ("TESTE ESPECIAL: Dados Realistas", tester.test_realistic_data_scenario),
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
    print(f"📊 RESULTADOS FINAIS - SISTEMA EXPANDIDO TALHÃO/LOTE")
    print(f"{'='*80}")
    print(f"Total API calls: {tester.tests_run}")
    print(f"Successful calls: {tester.tests_passed}")
    print(f"Failed calls: {tester.tests_run - tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    print(f"Records created: {len(tester.created_records)}")
    
    if failed_tests:
        print(f"\n❌ Testes que falharam:")
        for test in failed_tests:
            print(f"   - {test}")
        print(f"\n🔥 SISTEMA EXPANDIDO DE TALHÃO/LOTE: FALHAS DETECTADAS")
        return 1
    else:
        print(f"\n✅ Todos os testes passaram!")
        print(f"\n🎉 SISTEMA EXPANDIDO DE TALHÃO/LOTE: FUNCIONANDO PERFEITAMENTE!")
        print(f"\n📋 FUNCIONALIDADES VALIDADAS:")
        print(f"   ✅ Sangria → talhao_lote_sangria")
        print(f"   ✅ Reposição → talhao_lote_reposicao")
        print(f"   ✅ Sangria Perdida → talhao_lote_sangria_perdida")
        print(f"   ✅ Fungicida → talhao_lote_fungicida")
        print(f"   ✅ Ethrel → talhao_lote_ethrel")
        print(f"\n🏆 SISTEMA PRONTO PARA GESTÃO DETALHADA POR ÁREA!")
        return 0

if __name__ == "__main__":
    sys.exit(main())