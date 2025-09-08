import requests
import sys
from datetime import datetime
import json

class NumericFieldsEditingTester:
    def __init__(self, base_url="https://agri-talent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_token = None
        self.test_user = None
        self.test_property_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_records = []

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
        """Setup test user and property for numeric fields testing"""
        print("\n🔧 SETTING UP TEST ENVIRONMENT")
        print("=" * 60)
        
        # Create test user
        timestamp = datetime.now().strftime('%H%M%S')
        user_data = {
            "email": f"numeric{timestamp}@teste.com",
            "password": "teste123",
            "name": "Teste Campos Numéricos",
            "user_type": "employer",
            "phone": "(11) 99999-9999",
            "company": "Fazenda Teste Numéricos"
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
        
        # Create test property
        property_data = {
            "name": "Fazenda Teste Campos Numéricos",
            "location": "São Paulo, Brasil",
            "culture_age_years": 10,
            "total_area_hectares": 75.0,
            "notes": "Propriedade para teste de edição de campos numéricos"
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

    def test_create_with_empty_numeric_fields(self):
        """Test 1: Criação com campos numéricos vazios/0"""
        print("\n🔍 TESTE 1: CRIAÇÃO COM CAMPOS NUMÉRICOS VAZIOS/0")
        print("=" * 60)
        
        # Test creating record with 0 values for numeric fields
        record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-15",
            "sangria": True,
            "reposicao": 0,  # Zero value
            "sangria_perdida": 0,  # Zero value
            "chuva_mm": 0.0,  # Zero value
            "producao_kg": 0.0,  # Zero value
            "fungicida": False,
            "ethrel": False,
            "observacoes": "Teste criação com campos numéricos zerados"
        }
        
        success, response = self.run_test(
            "Create Record with Zero Numeric Fields",
            "POST",
            "bleeding-records",
            200,
            data=record_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to create record with zero numeric fields")
            return False
            
        record_id = response.get('id')
        if not record_id:
            print("❌ No record ID returned")
            return False
            
        # Verify zero values were saved correctly
        expected_values = {
            'reposicao': 0,
            'sangria_perdida': 0,
            'chuva_mm': 0.0,
            'producao_kg': 0.0
        }
        
        for field, expected_value in expected_values.items():
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ Field {field}: expected {expected_value}, got {actual_value}")
                return False
            print(f"✅ Field {field}: correctly saved as {actual_value}")
        
        self.test_records.append({
            'id': record_id,
            'date': record_data['date'],
            'description': 'Zero values test'
        })
        
        print("✅ TESTE 1 PASSOU: Backend aceita valores 0 corretamente")
        return True

    def test_edit_from_values_to_zero(self):
        """Test 2: Edição de valores diferentes para 0"""
        print("\n🔍 TESTE 2: EDIÇÃO DE VALORES DIFERENTES PARA 0")
        print("=" * 60)
        
        # Step 1: Create record with non-zero values
        initial_record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-16",
            "sangria": True,
            "reposicao": 5,  # Initial non-zero value
            "sangria_perdida": 2,  # Initial non-zero value
            "chuva_mm": 10.5,  # Initial non-zero value
            "producao_kg": 35.7,  # Initial non-zero value
            "fungicida": True,
            "ethrel": False,
            "observacoes": "Registro inicial com valores não-zero"
        }
        
        success, response = self.run_test(
            "Create Record with Non-Zero Values",
            "POST",
            "bleeding-records",
            200,
            data=initial_record_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to create initial record")
            return False
            
        record_id = response.get('id')
        print(f"✅ Initial record created: {record_id}")
        print(f"   Initial values: reposicao={response.get('reposicao')}, sangria_perdida={response.get('sangria_perdida')}, chuva_mm={response.get('chuva_mm')}")
        
        # Step 2: Update to zero values
        update_data = {
            "reposicao": 0,  # Change to zero
            "sangria_perdida": 0,  # Change to zero
            "chuva_mm": 0.0,  # Change to zero
            "observacoes": "Atualizado para valores zero - teste de edição"
        }
        
        success, response = self.run_test(
            "Update Values to Zero",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=update_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to update values to zero")
            return False
            
        # Verify values were updated to zero
        expected_zero_values = {
            'reposicao': 0,
            'sangria_perdida': 0,
            'chuva_mm': 0.0
        }
        
        for field, expected_value in expected_zero_values.items():
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ Field {field}: expected {expected_value}, got {actual_value}")
                return False
            print(f"✅ Field {field}: successfully updated to {actual_value}")
        
        # Verify producao_kg remained unchanged (not in update)
        if response.get('producao_kg') != 35.7:
            print(f"❌ producao_kg unexpectedly changed: expected 35.7, got {response.get('producao_kg')}")
            return False
        print(f"✅ producao_kg remained unchanged: {response.get('producao_kg')}")
        
        self.test_records.append({
            'id': record_id,
            'date': initial_record_data['date'],
            'description': 'Values to zero test'
        })
        
        print("✅ TESTE 2 PASSOU: Valores são zerados corretamente durante edição")
        return True

    def test_edit_from_zero_to_values(self):
        """Test 3: Edição de valores 0 para valores positivos"""
        print("\n🔍 TESTE 3: EDIÇÃO DE VALORES 0 PARA VALORES POSITIVOS")
        print("=" * 60)
        
        # Step 1: Create record with zero values
        initial_record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-17",
            "sangria": False,
            "reposicao": 0,  # Initial zero value
            "sangria_perdida": 0,  # Initial zero value
            "chuva_mm": 0.0,  # Initial zero value
            "producao_kg": 0.0,  # Initial zero value
            "fungicida": False,
            "ethrel": False,
            "observacoes": "Registro inicial com valores zero"
        }
        
        success, response = self.run_test(
            "Create Record with Zero Values",
            "POST",
            "bleeding-records",
            200,
            data=initial_record_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to create initial record with zeros")
            return False
            
        record_id = response.get('id')
        print(f"✅ Initial record with zeros created: {record_id}")
        
        # Step 2: Update to positive values
        update_data = {
            "sangria": True,  # Enable bleeding
            "reposicao": 3,  # Change from 0 to 3
            "sangria_perdida": 1,  # Change from 0 to 1
            "chuva_mm": 15.2,  # Change from 0.0 to 15.2
            "producao_kg": 42.8,  # Change from 0.0 to 42.8
            "observacoes": "Atualizado de zeros para valores positivos"
        }
        
        success, response = self.run_test(
            "Update Zero Values to Positive",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=update_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to update zero values to positive")
            return False
            
        # Verify values were updated correctly
        expected_values = {
            'sangria': True,
            'reposicao': 3,
            'sangria_perdida': 1,
            'chuva_mm': 15.2,
            'producao_kg': 42.8
        }
        
        for field, expected_value in expected_values.items():
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ Field {field}: expected {expected_value}, got {actual_value}")
                return False
            print(f"✅ Field {field}: successfully updated to {actual_value}")
        
        self.test_records.append({
            'id': record_id,
            'date': initial_record_data['date'],
            'description': 'Zero to positive values test'
        })
        
        print("✅ TESTE 3 PASSOU: Valores zero são atualizados corretamente para valores positivos")
        return True

    def test_optional_numeric_fields_validation(self):
        """Test 4: Campos numéricos opcionais aceitam 0 sem problemas"""
        print("\n🔍 TESTE 4: VALIDAÇÃO DE CAMPOS NUMÉRICOS OPCIONAIS")
        print("=" * 60)
        
        # Test various combinations of zero and non-zero values
        test_cases = [
            {
                "name": "Only reposicao = 0",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-18",
                    "sangria": True,
                    "reposicao": 0,  # Only this field is 0
                    "sangria_perdida": 2,
                    "chuva_mm": 5.5,
                    "producao_kg": 25.0
                }
            },
            {
                "name": "Only sangria_perdida = 0",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-19",
                    "sangria": True,
                    "reposicao": 1,
                    "sangria_perdida": 0,  # Only this field is 0
                    "chuva_mm": 8.2,
                    "producao_kg": 30.5
                }
            },
            {
                "name": "Only chuva_mm = 0.0",
                "data": {
                    "property_id": self.test_property_id,
                    "date": "2025-01-20",
                    "sangria": True,
                    "reposicao": 2,
                    "sangria_perdida": 1,
                    "chuva_mm": 0.0,  # Only this field is 0
                    "producao_kg": 28.7
                }
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            success, response = self.run_test(
                f"Test Case {i+1}: {test_case['name']}",
                "POST",
                "bleeding-records",
                200,
                data=test_case['data'],
                token=self.test_token
            )
            
            if not success:
                print(f"❌ Failed test case: {test_case['name']}")
                return False
                
            # Verify the zero field was saved correctly
            for field, value in test_case['data'].items():
                if field in ['property_id', 'date']:
                    continue
                actual_value = response.get(field)
                if actual_value != value:
                    print(f"❌ {test_case['name']} - Field {field}: expected {value}, got {actual_value}")
                    return False
            
            print(f"✅ {test_case['name']}: All fields saved correctly")
            
            self.test_records.append({
                'id': response.get('id'),
                'date': test_case['data']['date'],
                'description': test_case['name']
            })
        
        print("✅ TESTE 4 PASSOU: Campos numéricos opcionais aceitam 0 sem problemas de validação")
        return True

    def test_data_types_validation(self):
        """Test 5: Confirmação de tipos de dados corretos"""
        print("\n🔍 TESTE 5: CONFIRMAÇÃO DE TIPOS DE DADOS")
        print("=" * 60)
        
        # Create record with specific data types
        record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-21",
            "sangria": True,
            "reposicao": 5,  # Should be int
            "sangria_perdida": 2,  # Should be int
            "chuva_mm": 12.75,  # Should be float
            "producao_kg": 38.25,  # Should be float
            "fungicida": False,
            "ethrel": True,
            "observacoes": "Teste de tipos de dados"
        }
        
        success, response = self.run_test(
            "Create Record for Data Type Validation",
            "POST",
            "bleeding-records",
            200,
            data=record_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to create record for data type validation")
            return False
            
        record_id = response.get('id')
        
        # Verify data types in response
        type_checks = [
            ('reposicao', int, response.get('reposicao')),
            ('sangria_perdida', int, response.get('sangria_perdida')),
            ('chuva_mm', (int, float), response.get('chuva_mm')),
            ('producao_kg', (int, float), response.get('producao_kg')),
            ('sangria', bool, response.get('sangria')),
            ('fungicida', bool, response.get('fungicida')),
            ('ethrel', bool, response.get('ethrel'))
        ]
        
        for field_name, expected_type, actual_value in type_checks:
            if not isinstance(actual_value, expected_type):
                print(f"❌ Field {field_name}: expected type {expected_type}, got {type(actual_value)} with value {actual_value}")
                return False
            print(f"✅ Field {field_name}: correct type {type(actual_value).__name__} with value {actual_value}")
        
        # Test GET to confirm types are preserved
        success, get_response = self.run_test(
            "GET Record to Verify Data Types",
            "GET",
            f"bleeding-records/{self.test_property_id}?month=2025-01",
            200,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to get records for type verification")
            return False
            
        # Find our record in the response
        found_record = None
        for record in get_response:
            if record.get('id') == record_id:
                found_record = record
                break
        
        if not found_record:
            print("❌ Record not found in GET response")
            return False
            
        # Verify types are preserved in GET response
        for field_name, expected_type, _ in type_checks:
            actual_value = found_record.get(field_name)
            if not isinstance(actual_value, expected_type):
                print(f"❌ GET response - Field {field_name}: expected type {expected_type}, got {type(actual_value)}")
                return False
            print(f"✅ GET response - Field {field_name}: correct type preserved")
        
        self.test_records.append({
            'id': record_id,
            'date': record_data['date'],
            'description': 'Data types validation test'
        })
        
        print("✅ TESTE 5 PASSOU: Backend recebe e retorna tipos de dados corretos")
        print("   - reposicao/sangria_perdida: int")
        print("   - chuva_mm/producao_kg: float")
        print("   - sangria/fungicida/ethrel: bool")
        return True

    def test_edge_cases_numeric_editing(self):
        """Test 6: Casos extremos de edição numérica"""
        print("\n🔍 TESTE 6: CASOS EXTREMOS DE EDIÇÃO NUMÉRICA")
        print("=" * 60)
        
        # Create initial record
        initial_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-22",
            "sangria": True,
            "reposicao": 10,
            "sangria_perdida": 5,
            "chuva_mm": 25.75,
            "producao_kg": 50.25,
            "observacoes": "Registro para testes de casos extremos"
        }
        
        success, response = self.run_test(
            "Create Record for Edge Cases",
            "POST",
            "bleeding-records",
            200,
            data=initial_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to create record for edge cases")
            return False
            
        record_id = response.get('id')
        print(f"✅ Initial record created: {record_id}")
        
        # Test Case 1: Update only one field to zero
        success, response = self.run_test(
            "Edge Case 1: Update only reposicao to 0",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data={"reposicao": 0},
            token=self.test_token
        )
        
        if not success or response.get('reposicao') != 0:
            print("❌ Failed to update only reposicao to 0")
            return False
        print("✅ Edge Case 1: Successfully updated only reposicao to 0")
        
        # Verify other fields remained unchanged
        if (response.get('sangria_perdida') != 5 or 
            response.get('chuva_mm') != 25.75 or 
            response.get('producao_kg') != 50.25):
            print("❌ Other fields were unexpectedly changed")
            return False
        print("✅ Other fields remained unchanged")
        
        # Test Case 2: Update multiple fields, some to zero, some to new values
        update_data = {
            "reposicao": 3,  # Change from 0 to 3
            "sangria_perdida": 0,  # Change from 5 to 0
            "chuva_mm": 0.0,  # Change from 25.75 to 0.0
            "producao_kg": 75.5  # Change from 50.25 to 75.5
        }
        
        success, response = self.run_test(
            "Edge Case 2: Mixed updates (some to zero, some to new values)",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=update_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed mixed update")
            return False
            
        # Verify all updates
        for field, expected_value in update_data.items():
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ Field {field}: expected {expected_value}, got {actual_value}")
                return False
            print(f"✅ Field {field}: correctly updated to {actual_value}")
        
        # Test Case 3: Update with decimal precision
        success, response = self.run_test(
            "Edge Case 3: Decimal precision test",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data={"chuva_mm": 12.345, "producao_kg": 67.89},
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed decimal precision update")
            return False
            
        # Check decimal precision (allowing for floating point precision)
        chuva_actual = response.get('chuva_mm')
        producao_actual = response.get('producao_kg')
        
        if abs(chuva_actual - 12.345) > 0.001:
            print(f"❌ chuva_mm precision issue: expected 12.345, got {chuva_actual}")
            return False
        if abs(producao_actual - 67.89) > 0.001:
            print(f"❌ producao_kg precision issue: expected 67.89, got {producao_actual}")
            return False
            
        print(f"✅ Decimal precision preserved: chuva_mm={chuva_actual}, producao_kg={producao_actual}")
        
        self.test_records.append({
            'id': record_id,
            'date': initial_data['date'],
            'description': 'Edge cases test'
        })
        
        print("✅ TESTE 6 PASSOU: Todos os casos extremos de edição funcionam corretamente")
        return True

    def test_comprehensive_workflow(self):
        """Test 7: Fluxo completo simulando problema do usuário"""
        print("\n🔍 TESTE 7: FLUXO COMPLETO - SIMULAÇÃO DO PROBLEMA DO USUÁRIO")
        print("=" * 60)
        
        # Simulate the exact user workflow described in the problem
        print("Simulando: Usuário cria registro, depois tenta editar campos numéricos para 0")
        
        # Step 1: Create record as user would (with some values)
        initial_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-23",
            "sangria": True,
            "reposicao": 2,  # User initially enters 2
            "sangria_perdida": 1,  # User initially enters 1
            "chuva_mm": 8.5,  # User initially enters 8.5
            "producao_kg": 35.0,
            "fungicida": True,
            "observacoes": "Registro inicial do usuário"
        }
        
        success, response = self.run_test(
            "User Creates Initial Record",
            "POST",
            "bleeding-records",
            200,
            data=initial_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to create initial user record")
            return False
            
        record_id = response.get('id')
        print(f"✅ User record created: {record_id}")
        print(f"   Initial values: reposicao={response.get('reposicao')}, sangria_perdida={response.get('sangria_perdida')}, chuva_mm={response.get('chuva_mm')}")
        
        # Step 2: User realizes they need to correct the values to 0 (the reported problem)
        print("\n📝 Usuário percebe que precisa corrigir os valores para 0...")
        
        correction_data = {
            "reposicao": 0,  # User wants to delete/zero this value
            "sangria_perdida": 0,  # User wants to delete/zero this value
            "chuva_mm": 0.0,  # User wants to delete/zero this value
            "observacoes": "Corrigido pelo usuário - valores zerados conforme necessário"
        }
        
        success, response = self.run_test(
            "User Corrects Values to Zero (THE REPORTED PROBLEM)",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=correction_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ PROBLEMA CONFIRMADO: Usuário não consegue zerar os valores!")
            return False
            
        # Verify the correction worked
        print("\n🔍 Verificando se a correção funcionou...")
        
        expected_corrections = {
            'reposicao': 0,
            'sangria_perdida': 0,
            'chuva_mm': 0.0
        }
        
        for field, expected_value in expected_corrections.items():
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ PROBLEMA: Campo {field} não foi zerado corretamente: esperado {expected_value}, obtido {actual_value}")
                return False
            print(f"✅ Campo {field}: corretamente zerado para {actual_value}")
        
        # Verify producao_kg remained unchanged (not in correction)
        if response.get('producao_kg') != 35.0:
            print(f"❌ producao_kg foi alterado inesperadamente: esperado 35.0, obtido {response.get('producao_kg')}")
            return False
        print(f"✅ producao_kg permaneceu inalterado: {response.get('producao_kg')}")
        
        # Step 3: User later wants to add values back (reverse operation)
        print("\n📝 Usuário depois quer adicionar valores novamente...")
        
        new_values_data = {
            "reposicao": 4,  # User adds new value
            "sangria_perdida": 2,  # User adds new value
            "chuva_mm": 15.8,  # User adds new value
            "observacoes": "Valores adicionados novamente pelo usuário"
        }
        
        success, response = self.run_test(
            "User Adds Values Back",
            "PUT",
            f"bleeding-records/{record_id}",
            200,
            data=new_values_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed to add values back")
            return False
            
        # Verify new values were set correctly
        for field, expected_value in new_values_data.items():
            if field == 'observacoes':
                continue
            actual_value = response.get(field)
            if actual_value != expected_value:
                print(f"❌ Campo {field}: esperado {expected_value}, obtido {actual_value}")
                return False
            print(f"✅ Campo {field}: corretamente atualizado para {actual_value}")
        
        # Step 4: Final verification - GET the record to ensure persistence
        success, get_response = self.run_test(
            "Final Verification - GET Record",
            "GET",
            f"bleeding-records/{self.test_property_id}?month=2025-01",
            200,
            token=self.test_token
        )
        
        if not success:
            print("❌ Failed final GET verification")
            return False
            
        # Find our record
        found_record = None
        for record in get_response:
            if record.get('id') == record_id:
                found_record = record
                break
        
        if not found_record:
            print("❌ Record not found in final GET")
            return False
            
        # Verify final state
        final_expected = {
            'reposicao': 4,
            'sangria_perdida': 2,
            'chuva_mm': 15.8,
            'producao_kg': 35.0
        }
        
        for field, expected_value in final_expected.items():
            actual_value = found_record.get(field)
            if actual_value != expected_value:
                print(f"❌ Final state - Campo {field}: esperado {expected_value}, obtido {actual_value}")
                return False
            print(f"✅ Final state - Campo {field}: {actual_value}")
        
        self.test_records.append({
            'id': record_id,
            'date': initial_data['date'],
            'description': 'Complete user workflow test'
        })
        
        print("\n🎉 TESTE 7 PASSOU: FLUXO COMPLETO DO USUÁRIO FUNCIONA PERFEITAMENTE!")
        print("✅ Usuário PODE criar registros")
        print("✅ Usuário PODE editar valores para 0 (problema reportado RESOLVIDO)")
        print("✅ Usuário PODE adicionar valores novamente")
        print("✅ Todos os valores são persistidos corretamente")
        
        return True

    def run_all_tests(self):
        """Run all numeric fields editing tests"""
        print("🚀 INICIANDO TESTES DE EDIÇÃO DE CAMPOS NUMÉRICOS")
        print("=" * 80)
        print("PROBLEMA REPORTADO: Usuário não consegue deletar valor 0 dos campos")
        print("'sangria perdida', 'chuva', 'reposição' durante edição")
        print("=" * 80)
        
        # Setup
        if not self.setup_test_environment():
            print("❌ Failed to setup test environment")
            return False
        
        # Run all tests
        tests = [
            ("TESTE 1: Criação com campos vazios/0", self.test_create_with_empty_numeric_fields),
            ("TESTE 2: Edição de valores para 0", self.test_edit_from_values_to_zero),
            ("TESTE 3: Edição de 0 para valores positivos", self.test_edit_from_zero_to_values),
            ("TESTE 4: Validação de campos opcionais", self.test_optional_numeric_fields_validation),
            ("TESTE 5: Confirmação de tipos de dados", self.test_data_types_validation),
            ("TESTE 6: Casos extremos de edição", self.test_edge_cases_numeric_editing),
            ("TESTE 7: Fluxo completo do usuário", self.test_comprehensive_workflow),
        ]
        
        failed_tests = []
        
        for test_name, test_func in tests:
            print(f"\n{'='*20} {test_name} {'='*20}")
            try:
                if not test_func():
                    failed_tests.append(test_name)
                    print(f"❌ {test_name} FALHOU")
                else:
                    print(f"✅ {test_name} PASSOU")
            except Exception as e:
                failed_tests.append(test_name)
                print(f"❌ {test_name} FALHOU com exceção: {str(e)}")
        
        # Print final results
        print(f"\n{'='*80}")
        print(f"📊 RESULTADOS FINAIS - TESTES DE CAMPOS NUMÉRICOS")
        print(f"{'='*80}")
        print(f"Total de chamadas API: {self.tests_run}")
        print(f"Chamadas bem-sucedidas: {self.tests_passed}")
        print(f"Chamadas falharam: {self.tests_run - self.tests_passed}")
        print(f"Taxa de sucesso: {(self.tests_passed/self.tests_run)*100:.1f}%")
        print(f"Registros de teste criados: {len(self.test_records)}")
        
        if failed_tests:
            print(f"\n❌ Testes que falharam:")
            for test in failed_tests:
                print(f"   - {test}")
            print(f"\n🚨 PROBLEMA CONFIRMADO: {len(failed_tests)} teste(s) falharam")
            return False
        else:
            print(f"\n✅ TODOS OS TESTES PASSARAM!")
            print(f"\n🎉 CONCLUSÃO: PROBLEMA DE EDIÇÃO DE CAMPOS NUMÉRICOS FOI RESOLVIDO!")
            print(f"   ✅ Backend aceita valores 0 corretamente")
            print(f"   ✅ Edição de valores para 0 funciona")
            print(f"   ✅ Edição de 0 para valores positivos funciona")
            print(f"   ✅ Tipos de dados corretos (int/float)")
            print(f"   ✅ Validação não restringe valores 0")
            print(f"   ✅ Fluxo completo do usuário funciona")
            return True

def main():
    tester = NumericFieldsEditingTester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())