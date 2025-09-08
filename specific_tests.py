#!/usr/bin/env python3
"""
Specific tests for user-reported problems:
1. Missing talhão/lote field
2. Cannot delete records for correction
"""

import requests
import sys
from datetime import datetime
import json

class SpecificProblemTester:
    def __init__(self, base_url="https://agri-talent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_token = None
        self.test_property_id = None
        self.test_record_id = None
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
        """Create test user and property"""
        print("\n🔧 SETTING UP TEST ENVIRONMENT")
        print("=" * 60)
        
        # Create test user
        timestamp = datetime.now().strftime('%H%M%S')
        test_user_data = {
            "email": f"fazenda{timestamp}@correção.com",
            "password": "teste123",
            "name": "Fazenda Correção",
            "user_type": "employer",
            "phone": "(68) 99999-9999",
            "company": "Fazenda Correção Ltda"
        }
        
        success, response = self.run_test(
            "Create Test User",
            "POST",
            "register",
            200,
            data=test_user_data
        )
        
        if not success or 'token' not in response:
            print("❌ Failed to create test user")
            return False
            
        self.test_token = response['token']
        print(f"✅ Test User Created: {response['user']['id']}")
        
        # Create test property as specified in review request
        property_data = {
            "name": "Fazenda Correção",
            "location": "Acre, Brasil",
            "culture_age_years": 12,
            "total_area_hectares": 100.0,
            "notes": "Propriedade para teste dos problemas reportados pelo usuário"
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

    def test_talhao_lote_field(self):
        """Test 1: Talhão/Lote field functionality"""
        print("\n🔥 TESTE 1: CAMPO TALHÃO/LOTE")
        print("=" * 60)
        
        # Test POST /api/bleeding-records with talhao_lote field
        record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-15",
            "sangria": True,
            "talhao_lote": "Talhão Norte A1",  # SPECIFIC FIELD BEING TESTED
            "producao_kg": 35.7,
            "chuva_mm": 12.3,
            "reposicao": 2,
            "sangria_perdida": 1,
            "fungicida": True,
            "ethrel": False,
            "atividade_extra": "Sangria no talhão norte com boa produtividade",
            "observacoes": "Teste do campo talhão/lote conforme solicitado pelo usuário"
        }
        
        success, response = self.run_test(
            "POST /api/bleeding-records com talhao_lote",
            "POST",
            "bleeding-records",
            200,
            data=record_data,
            token=self.test_token
        )
        
        if not success or 'id' not in response:
            print("❌ FALHOU: Não conseguiu criar registro com talhão/lote")
            return False
            
        self.test_record_id = response['id']
        
        # Verify talhao_lote field was saved correctly
        if response.get('talhao_lote') != "Talhão Norte A1":
            print(f"❌ FALHOU: Campo talhão/lote não foi salvo corretamente")
            print(f"   Esperado: 'Talhão Norte A1', Recebido: '{response.get('talhao_lote')}'")
            return False
            
        print(f"✅ SUCESSO: Campo talhão/lote salvo corretamente: {response.get('talhao_lote')}")
        
        # Test GET to confirm talhao_lote appears in return
        success, response = self.run_test(
            "GET para confirmar talhao_lote no retorno",
            "GET",
            f"bleeding-records/{self.test_property_id}",
            200,
            token=self.test_token
        )
        
        if not success or not isinstance(response, list) or len(response) == 0:
            print("❌ FALHOU: Não conseguiu buscar registros ou nenhum registro encontrado")
            return False
            
        # Find our record and verify talhao_lote field
        found_record = None
        for record in response:
            if record.get('id') == self.test_record_id:
                found_record = record
                break
                
        if not found_record:
            print("❌ FALHOU: Registro criado não encontrado na resposta GET")
            return False
            
        if found_record.get('talhao_lote') != "Talhão Norte A1":
            print(f"❌ FALHOU: Campo talhão/lote não retornado corretamente no GET")
            print(f"   Esperado: 'Talhão Norte A1', Recebido: '{found_record.get('talhao_lote')}'")
            return False
            
        print(f"✅ SUCESSO: Campo talhão/lote retornado corretamente no GET: {found_record.get('talhao_lote')}")
        
        return True

    def test_record_deletion(self):
        """Test 2: Record deletion functionality"""
        print("\n🔥 TESTE 2: DELEÇÃO DE REGISTROS")
        print("=" * 60)
        
        # Create additional test record for deletion
        additional_record_data = {
            "property_id": self.test_property_id,
            "date": "2025-01-16",
            "sangria": True,
            "talhao_lote": "Talhão Sul B2",
            "producao_kg": 28.5,
            "chuva_mm": 8.7,
            "reposicao": 1,
            "sangria_perdida": 0,
            "fungicida": False,
            "ethrel": True,
            "observacoes": "Registro adicional para teste de deleção"
        }
        
        success, response = self.run_test(
            "Criar registro adicional para deleção",
            "POST",
            "bleeding-records",
            200,
            data=additional_record_data,
            token=self.test_token
        )
        
        if not success or 'id' not in response:
            print("❌ FALHOU: Não conseguiu criar registro adicional para teste de deleção")
            return False
            
        additional_record_id = response['id']
        print(f"✅ Registro adicional criado: {additional_record_id}")
        
        # Test DELETE /api/bleeding-records/{record_id}
        success, response = self.run_test(
            "DELETE /api/bleeding-records/{record_id}",
            "DELETE",
            f"bleeding-records/{additional_record_id}",
            200,
            token=self.test_token
        )
        
        if not success:
            print("❌ FALHOU: Não conseguiu deletar registro")
            return False
            
        print(f"✅ SUCESSO: Registro deletado com sucesso: {response.get('message', 'Sem mensagem')}")
        
        # Confirm record was removed (GET should not return it)
        success, response = self.run_test(
            "Confirmar que registro foi removido",
            "GET",
            f"bleeding-records/{self.test_property_id}",
            200,
            token=self.test_token
        )
        
        if not success:
            print("❌ FALHOU: Não conseguiu buscar registros após deleção")
            return False
            
        # Check that deleted record is not in the list
        deleted_record_found = False
        for record in response:
            if record.get('id') == additional_record_id:
                deleted_record_found = True
                break
                
        if deleted_record_found:
            print("❌ FALHOU: Registro deletado ainda aparece na resposta GET")
            return False
            
        print(f"✅ SUCESSO: Deleção confirmada - registro não aparece mais na resposta GET")
        print(f"   Registros restantes: {len(response)}")
        
        return True

    def test_edit_with_talhao_lote(self):
        """Test 3: Edit record with talhão/lote field"""
        print("\n🔥 TESTE 3: EDIÇÃO COM CAMPO TALHÃO/LOTE")
        print("=" * 60)
        
        if not self.test_record_id:
            print("❌ FALHOU: Nenhum registro de teste disponível para edição")
            return False
            
        # PUT to update only the talhao_lote field
        update_data = {
            "talhao_lote": "Talhão Atualizado A3"
        }
        
        success, response = self.run_test(
            "PUT para atualizar apenas campo talhao_lote",
            "PUT",
            f"bleeding-records/{self.test_record_id}",
            200,
            data=update_data,
            token=self.test_token
        )
        
        if not success:
            print("❌ FALHOU: Não conseguiu atualizar campo talhão/lote")
            return False
            
        # Verify update worked correctly
        if response.get('talhao_lote') != "Talhão Atualizado A3":
            print(f"❌ FALHOU: Atualização do talhão/lote não funcionou")
            print(f"   Esperado: 'Talhão Atualizado A3', Recebido: '{response.get('talhao_lote')}'")
            return False
            
        print(f"✅ SUCESSO: Campo talhão/lote atualizado com sucesso: {response.get('talhao_lote')}")
        
        return True

    def test_deletion_authorization(self):
        """Test 4: Authorization in deletion"""
        print("\n🔥 TESTE 4: AUTORIZAÇÃO EM DELEÇÃO")
        print("=" * 60)
        
        if not self.test_record_id:
            print("❌ FALHOU: Nenhum registro de teste disponível para teste de autorização")
            return False
            
        # Create another user to test unauthorized deletion
        timestamp = datetime.now().strftime('%H%M%S')
        other_user_data = {
            "email": f"outro{timestamp}@fazenda.com",
            "password": "teste123",
            "name": "Outro Usuário",
            "user_type": "employer",
            "phone": "(68) 88888-8888",
            "company": "Outra Fazenda Ltda"
        }
        
        success, response = self.run_test(
            "Criar outro usuário para teste de autorização",
            "POST",
            "register",
            200,
            data=other_user_data
        )
        
        if not success or 'token' not in response:
            print("❌ FALHOU: Não conseguiu criar outro usuário")
            return False
            
        other_token = response['token']
        print(f"✅ Outro usuário criado: {response['user']['id']}")
        
        # Try to delete the first user's record with the second user's token
        success, response = self.run_test(
            "Tentar deletar registro de outro usuário",
            "DELETE",
            f"bleeding-records/{self.test_record_id}",
            404,  # Should return 404 (not found/not authorized)
            token=other_token
        )
        
        if not success:
            print("❌ FALHOU: Teste de autorização falhou - deleção deveria ter sido bloqueada")
            return False
            
        print("✅ SUCESSO: Deleção não autorizada foi bloqueada corretamente com resposta 404")
        
        return True

def main():
    print("🚀 TESTES ESPECÍFICOS PARA PROBLEMAS REPORTADOS PELO USUÁRIO")
    print("=" * 80)
    print("PROBLEMAS TESTADOS:")
    print("1. Falta campo para especificar talhão/lote de trabalho")
    print("2. Não consegue deletar registros para correção")
    print("=" * 80)
    
    tester = SpecificProblemTester()
    
    # Setup test environment
    if not tester.setup_test_environment():
        print("\n❌ FALHA NA CONFIGURAÇÃO DO AMBIENTE DE TESTE")
        return 1
    
    # Run specific tests
    test_results = []
    
    # Test 1: Talhão/Lote field
    result1 = tester.test_talhao_lote_field()
    test_results.append(("Campo Talhão/Lote", result1))
    
    # Test 2: Record deletion
    result2 = tester.test_record_deletion()
    test_results.append(("Deleção de Registros", result2))
    
    # Test 3: Edit with talhão/lote
    result3 = tester.test_edit_with_talhao_lote()
    test_results.append(("Edição com Talhão/Lote", result3))
    
    # Test 4: Deletion authorization
    result4 = tester.test_deletion_authorization()
    test_results.append(("Autorização em Deleção", result4))
    
    # Print final results
    print(f"\n{'='*80}")
    print(f"📊 RESULTADOS FINAIS DOS TESTES ESPECÍFICOS")
    print(f"{'='*80}")
    print(f"Total de chamadas API: {tester.tests_run}")
    print(f"Chamadas bem-sucedidas: {tester.tests_passed}")
    print(f"Chamadas falharam: {tester.tests_run - tester.tests_passed}")
    print(f"Taxa de sucesso: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    print(f"\n🎯 RESULTADOS POR PROBLEMA:")
    all_passed = True
    for test_name, result in test_results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print(f"\n🎉 TODOS OS PROBLEMAS REPORTADOS FORAM CORRIGIDOS!")
        print(f"✅ Campo talhão/lote: FUNCIONANDO")
        print(f"✅ Deleção de registros: FUNCIONANDO")
        print(f"✅ Edição com talhão/lote: FUNCIONANDO")
        print(f"✅ Autorização em deleção: FUNCIONANDO")
        return 0
    else:
        print(f"\n❌ ALGUNS PROBLEMAS AINDA PRECISAM SER CORRIGIDOS")
        return 1

if __name__ == "__main__":
    sys.exit(main())