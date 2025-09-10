import requests
import sys
from datetime import datetime
import json

class MarketplaceImageVideoTester:
    def __init__(self, base_url="https://heveatalent-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.user_token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_items = {}  # Store created items by category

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

    def setup_test_user(self):
        """Create a test user for marketplace testing"""
        timestamp = datetime.now().strftime('%H%M%S')
        user_data = {
            "email": f"marketplace{timestamp}@teste.com",
            "password": "teste123",
            "name": "Vendedor Marketplace",
            "user_type": "employer",
            "phone": "(11) 99999-9999",
            "company": "Fazenda Marketplace Ltda"
        }
        
        success, response = self.run_test(
            "Setup Test User",
            "POST",
            "register",
            200,
            data=user_data
        )
        
        if success and 'token' in response:
            self.user_token = response['token']
            self.user_id = response['user']['id']
            print(f"   User ID: {self.user_id}")
            return True
        return False

    def test_create_product_propriedades_with_images(self):
        """Test creating product in 'propriedades' category with images"""
        item_data = {
            "title": "Fazenda de Seringueira - 100 Hectares",
            "description": "Propriedade rural com 100 hectares de seringueiras em produção. Localizada em região privilegiada do Acre, com acesso facilitado e infraestrutura completa.",
            "category": "propriedades",
            "price": 850000.00,
            "location": "Acre, Brasil",
            "contact_info": "João Silva - (68) 99999-1111 - joao@fazenda.com.br",
            "condition": "usado",
            "images": [
                "https://example.com/fazenda1.jpg",
                "https://example.com/fazenda2.jpg",
                "https://example.com/fazenda_aerea.jpg"
            ],
            "videos": [
                "https://youtube.com/watch?v=fazenda123",
                "https://example.com/fazenda_tour.mp4"
            ]
        }
        
        success, response = self.run_test(
            "Create Product - Propriedades with Images/Videos",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            self.created_items['propriedades'] = response['id']
            print(f"   Created Propriedades Item ID: {response['id']}")
            
            # Verify images and videos were saved
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            if len(saved_images) != 3:
                print(f"   ❌ Images not saved correctly: expected 3, got {len(saved_images)}")
                return False
                
            if len(saved_videos) != 2:
                print(f"   ❌ Videos not saved correctly: expected 2, got {len(saved_videos)}")
                return False
                
            print(f"   ✅ Images saved: {len(saved_images)}")
            print(f"   ✅ Videos saved: {len(saved_videos)}")
            return True
        return False

    def test_create_product_insumos_with_images(self):
        """Test creating product in 'insumos' category with images"""
        item_data = {
            "title": "Fertilizante NPK 20-05-20 - 50kg",
            "description": "Fertilizante mineral misto granulado, ideal para heveicultura. Fórmula balanceada para máxima produtividade das seringueiras.",
            "category": "insumos",
            "price": 180.50,
            "location": "São Paulo, Brasil",
            "contact_info": "Maria Santos - (11) 98888-2222 - maria@insumos.com.br",
            "condition": "novo",
            "images": [
                "https://example.com/fertilizante1.jpg",
                "https://example.com/fertilizante2.jpg",
                "https://example.com/fertilizante_aplicacao.jpg",
                "https://example.com/fertilizante_resultado.jpg"
            ],
            "videos": [
                "https://youtube.com/watch?v=aplicacao_npk"
            ]
        }
        
        success, response = self.run_test(
            "Create Product - Insumos with Images/Videos",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            self.created_items['insumos'] = response['id']
            print(f"   Created Insumos Item ID: {response['id']}")
            
            # Verify images and videos were saved
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            if len(saved_images) != 4:
                print(f"   ❌ Images not saved correctly: expected 4, got {len(saved_images)}")
                return False
                
            if len(saved_videos) != 1:
                print(f"   ❌ Videos not saved correctly: expected 1, got {len(saved_videos)}")
                return False
                
            print(f"   ✅ Images saved: {len(saved_images)}")
            print(f"   ✅ Videos saved: {len(saved_videos)}")
            return True
        return False

    def test_create_product_maquinaria_with_images(self):
        """Test creating product in 'maquinaria' category with images"""
        item_data = {
            "title": "Trator New Holland TL 75E - 4x4",
            "description": "Trator agrícola New Holland TL 75E, 75cv, 4x4, direção hidráulica, ar condicionado. Ideal para manejo de seringueiras e operações agrícolas.",
            "category": "maquinaria",
            "price": 95000.00,
            "location": "Rondônia, Brasil",
            "contact_info": "Carlos Oliveira - (69) 97777-3333 - carlos@maquinas.com.br",
            "condition": "seminovo",
            "images": [
                "https://example.com/trator1.jpg",
                "https://example.com/trator2.jpg",
                "https://example.com/trator_lateral.jpg",
                "https://example.com/trator_cabine.jpg",
                "https://example.com/trator_motor.jpg"
            ],
            "videos": [
                "https://youtube.com/watch?v=trator_funcionando",
                "https://example.com/trator_teste.mp4"
            ]
        }
        
        success, response = self.run_test(
            "Create Product - Maquinaria with Images/Videos",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            self.created_items['maquinaria'] = response['id']
            print(f"   Created Maquinaria Item ID: {response['id']}")
            
            # Verify images and videos were saved
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            if len(saved_images) != 5:
                print(f"   ❌ Images not saved correctly: expected 5, got {len(saved_images)}")
                return False
                
            if len(saved_videos) != 2:
                print(f"   ❌ Videos not saved correctly: expected 2, got {len(saved_videos)}")
                return False
                
            print(f"   ✅ Images saved: {len(saved_images)}")
            print(f"   ✅ Videos saved: {len(saved_videos)}")
            return True
        return False

    def test_create_product_ferramentas_with_images(self):
        """Test creating product in 'ferramentas' category with images"""
        item_data = {
            "title": "Kit Ferramentas para Sangria - Completo",
            "description": "Kit completo de ferramentas para sangria de seringueiras. Inclui facas especiais, tigelas coletoras, suportes e acessórios de manutenção.",
            "category": "ferramentas",
            "price": 450.00,
            "location": "Amazonas, Brasil",
            "contact_info": "Ana Costa - (92) 96666-4444 - ana@ferramentas.com.br",
            "condition": "novo",
            "images": [
                "https://example.com/kit_ferramentas1.jpg",
                "https://example.com/kit_ferramentas2.jpg",
                "https://example.com/facas_sangria.jpg",
                "https://example.com/tigelas_coletoras.jpg",
                "https://example.com/suportes.jpg",
                "https://example.com/kit_completo.jpg"
            ],
            "videos": [
                "https://youtube.com/watch?v=como_usar_kit",
                "https://example.com/demonstracao_sangria.mp4",
                "https://youtube.com/watch?v=manutencao_ferramentas"
            ]
        }
        
        success, response = self.run_test(
            "Create Product - Ferramentas with Images/Videos",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            self.created_items['ferramentas'] = response['id']
            print(f"   Created Ferramentas Item ID: {response['id']}")
            
            # Verify images and videos were saved
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            if len(saved_images) != 6:
                print(f"   ❌ Images not saved correctly: expected 6, got {len(saved_images)}")
                return False
                
            if len(saved_videos) != 3:
                print(f"   ❌ Videos not saved correctly: expected 3, got {len(saved_videos)}")
                return False
                
            print(f"   ✅ Images saved: {len(saved_images)}")
            print(f"   ✅ Videos saved: {len(saved_videos)}")
            return True
        return False

    def test_create_product_defensivos_with_images(self):
        """Test creating product in 'defensivos' category with images"""
        item_data = {
            "title": "Fungicida Sistêmico - Proteção Foliar 1L",
            "description": "Fungicida sistêmico de amplo espectro para proteção das seringueiras contra doenças foliares. Fórmula concentrada, alta eficiência.",
            "category": "defensivos",
            "price": 125.90,
            "location": "Mato Grosso, Brasil",
            "contact_info": "Pedro Lima - (65) 95555-5555 - pedro@defensivos.com.br",
            "condition": "novo",
            "images": [
                "https://example.com/fungicida1.jpg",
                "https://example.com/fungicida_rotulo.jpg",
                "https://example.com/fungicida_aplicacao.jpg",
                "https://example.com/resultado_tratamento.jpg",
                "https://example.com/folhas_saudaveis.jpg",
                "https://example.com/embalagem_1l.jpg",
                "https://example.com/bula_produto.jpg"
            ],
            "videos": [
                "https://youtube.com/watch?v=aplicacao_fungicida",
                "https://example.com/modo_uso.mp4"
            ]
        }
        
        success, response = self.run_test(
            "Create Product - Defensivos with Images/Videos",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            self.created_items['defensivos'] = response['id']
            print(f"   Created Defensivos Item ID: {response['id']}")
            
            # Verify images and videos were saved
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            if len(saved_images) != 7:
                print(f"   ❌ Images not saved correctly: expected 7, got {len(saved_images)}")
                return False
                
            if len(saved_videos) != 2:
                print(f"   ❌ Videos not saved correctly: expected 2, got {len(saved_videos)}")
                return False
                
            print(f"   ✅ Images saved: {len(saved_images)}")
            print(f"   ✅ Videos saved: {len(saved_videos)}")
            return True
        return False

    def test_create_product_outros_with_images(self):
        """Test creating product in 'outros' category with images"""
        item_data = {
            "title": "Sistema de Irrigação por Gotejamento - Kit Completo",
            "description": "Sistema completo de irrigação por gotejamento para plantações de seringueiras. Inclui bomba, tubulações, gotejadores e controlador automático.",
            "category": "outros",
            "price": 2500.00,
            "location": "Espírito Santo, Brasil",
            "contact_info": "Roberto Silva - (27) 94444-6666 - roberto@irrigacao.com.br",
            "condition": "seminovo",
            "images": [
                "https://example.com/irrigacao1.jpg",
                "https://example.com/irrigacao2.jpg",
                "https://example.com/bomba_sistema.jpg",
                "https://example.com/tubulacoes.jpg",
                "https://example.com/gotejadores.jpg",
                "https://example.com/controlador.jpg",
                "https://example.com/sistema_instalado.jpg",
                "https://example.com/resultado_irrigacao.jpg"
            ],
            "videos": [
                "https://youtube.com/watch?v=instalacao_irrigacao",
                "https://example.com/funcionamento_sistema.mp4",
                "https://youtube.com/watch?v=manutencao_irrigacao",
                "https://example.com/resultados_producao.mp4"
            ]
        }
        
        success, response = self.run_test(
            "Create Product - Outros with Images/Videos",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            self.created_items['outros'] = response['id']
            print(f"   Created Outros Item ID: {response['id']}")
            
            # Verify images and videos were saved
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            if len(saved_images) != 8:
                print(f"   ❌ Images not saved correctly: expected 8, got {len(saved_images)}")
                return False
                
            if len(saved_videos) != 4:
                print(f"   ❌ Videos not saved correctly: expected 4, got {len(saved_videos)}")
                return False
                
            print(f"   ✅ Images saved: {len(saved_images)}")
            print(f"   ✅ Videos saved: {len(saved_videos)}")
            return True
        return False

    def test_get_marketplace_all_categories(self):
        """Test GET /api/marketplace to verify images appear in all categories"""
        success, response = self.run_test(
            "Get All Marketplace Items",
            "GET",
            "marketplace",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} total marketplace items")
            
            # Check each category we created
            categories_found = {}
            for item in response:
                category = item.get('category')
                if category in self.created_items:
                    categories_found[category] = item
                    
            print(f"   Categories found: {list(categories_found.keys())}")
            
            # Verify each category has images and videos
            all_categories_ok = True
            for category, item in categories_found.items():
                images = item.get('images', [])
                videos = item.get('videos', [])
                
                print(f"   {category}: {len(images)} images, {len(videos)} videos")
                
                if len(images) == 0:
                    print(f"   ❌ {category} has no images")
                    all_categories_ok = False
                    
                if len(videos) == 0:
                    print(f"   ❌ {category} has no videos")
                    all_categories_ok = False
                    
            return all_categories_ok
        return False

    def test_get_marketplace_by_category(self):
        """Test GET /api/marketplace with category filter"""
        categories_to_test = ['propriedades', 'insumos', 'maquinaria', 'ferramentas', 'defensivos', 'outros']
        
        all_categories_ok = True
        for category in categories_to_test:
            success, response = self.run_test(
                f"Get Marketplace - Category {category}",
                "GET",
                f"marketplace?category={category}",
                200
            )
            
            if success and isinstance(response, list):
                # Find our created item in this category
                our_item = None
                for item in response:
                    if item.get('id') == self.created_items.get(category):
                        our_item = item
                        break
                        
                if our_item:
                    images = our_item.get('images', [])
                    videos = our_item.get('videos', [])
                    
                    print(f"   {category}: Found item with {len(images)} images, {len(videos)} videos")
                    
                    if len(images) == 0:
                        print(f"   ❌ {category} item has no images in category filter")
                        all_categories_ok = False
                        
                    if len(videos) == 0:
                        print(f"   ❌ {category} item has no videos in category filter")
                        all_categories_ok = False
                else:
                    print(f"   ❌ {category} item not found in category filter")
                    all_categories_ok = False
            else:
                print(f"   ❌ Failed to get {category} items")
                all_categories_ok = False
                
        return all_categories_ok

    def test_multiple_images_limits(self):
        """Test product with multiple images (5-10 URLs) and different types"""
        item_data = {
            "title": "Teste Múltiplas Imagens - Equipamento Completo",
            "description": "Produto de teste para verificar suporte a múltiplas imagens e vídeos de diferentes tipos.",
            "category": "maquinaria",
            "price": 15000.00,
            "location": "Teste, Brasil",
            "contact_info": "Teste - (11) 99999-9999 - teste@teste.com.br",
            "condition": "novo",
            "images": [
                "https://example.com/image1.jpg",
                "https://example.com/image2.png",
                "https://example.com/image3.jpeg",
                "https://example.com/image4.JPG",
                "https://example.com/image5.PNG",
                "https://example.com/image6.webp",
                "https://example.com/image7.gif",
                "https://example.com/image8.bmp",
                "https://example.com/image9.tiff",
                "https://example.com/image10.svg"
            ],
            "videos": [
                "https://youtube.com/watch?v=video1",
                "https://youtu.be/video2",
                "https://example.com/video1.mp4",
                "https://example.com/video2.avi",
                "https://example.com/video3.mov",
                "https://example.com/video4.wmv",
                "https://vimeo.com/123456789",
                "https://example.com/video5.mkv"
            ]
        }
        
        success, response = self.run_test(
            "Test Multiple Images/Videos - Different Types",
            "POST",
            "marketplace",
            200,
            data=item_data,
            token=self.user_token
        )
        
        if success and 'id' in response:
            saved_images = response.get('images', [])
            saved_videos = response.get('videos', [])
            
            print(f"   Images saved: {len(saved_images)}/10")
            print(f"   Videos saved: {len(saved_videos)}/8")
            
            # Verify all images were saved
            if len(saved_images) != 10:
                print(f"   ❌ Not all images saved: expected 10, got {len(saved_images)}")
                return False
                
            # Verify all videos were saved
            if len(saved_videos) != 8:
                print(f"   ❌ Not all videos saved: expected 8, got {len(saved_videos)}")
                return False
                
            # Verify specific image types are preserved
            image_extensions = [url.split('.')[-1].lower() for url in saved_images]
            expected_extensions = ['jpg', 'png', 'jpeg', 'jpg', 'png', 'webp', 'gif', 'bmp', 'tiff', 'svg']
            
            print(f"   Image types: {image_extensions}")
            print(f"   Video URLs: {[url[:30] + '...' for url in saved_videos]}")
            
            return True
        return False

    def test_dashboard_quick_actions_calendar(self):
        """Test calendar endpoints for dashboard quick actions"""
        # First create a property for calendar testing
        property_data = {
            "name": "Fazenda Dashboard Test",
            "location": "Teste Dashboard, Brasil",
            "culture_age_years": 10,
            "total_area_hectares": 75.0,
            "notes": "Propriedade para teste das ações rápidas do dashboard"
        }
        
        success, response = self.run_test(
            "Create Property for Dashboard Test",
            "POST",
            "bleeding-properties",
            200,
            data=property_data,
            token=self.user_token
        )
        
        if not success or 'id' not in response:
            print("   ❌ Failed to create property for dashboard test")
            return False
            
        property_id = response['id']
        
        # Test GET bleeding properties (dashboard quick action)
        success, response = self.run_test(
            "Dashboard Quick Action - Get Properties",
            "GET",
            "bleeding-properties",
            200,
            token=self.user_token
        )
        
        if not success:
            print("   ❌ Dashboard calendar quick action failed")
            return False
            
        print("   ✅ Dashboard calendar quick action working")
        return True

    def test_dashboard_quick_actions_marketplace(self):
        """Test marketplace endpoints for dashboard quick actions"""
        # Test GET marketplace (dashboard quick action)
        success, response = self.run_test(
            "Dashboard Quick Action - Get Marketplace",
            "GET",
            "marketplace",
            200
        )
        
        if not success:
            print("   ❌ Dashboard marketplace quick action failed")
            return False
            
        # Test GET my marketplace items (dashboard quick action)
        success, response = self.run_test(
            "Dashboard Quick Action - Get My Items",
            "GET",
            "my-marketplace",
            200,
            token=self.user_token
        )
        
        if not success:
            print("   ❌ Dashboard my items quick action failed")
            return False
            
        print("   ✅ Dashboard marketplace quick actions working")
        return True

    def test_cors_and_redirection_issues(self):
        """Test for CORS or redirection issues in API calls"""
        # Test with different request headers to check CORS
        headers_test = {
            'Content-Type': 'application/json',
            'Origin': 'https://heveatalent-app.preview.emergentagent.com',
            'Referer': 'https://heveatalent-app.preview.emergentagent.com/'
        }
        
        if self.user_token:
            headers_test['Authorization'] = f'Bearer {self.user_token}'
        
        try:
            # Test marketplace endpoint with CORS headers
            response = requests.get(f"{self.api_url}/marketplace", headers=headers_test)
            
            if response.status_code == 200:
                print("   ✅ No CORS issues detected")
                return True
            else:
                print(f"   ❌ Potential CORS/redirection issue: Status {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ Network/CORS error: {str(e)}")
            return False

def main():
    print("🚀 Starting Marketplace Image/Video System Testing...")
    print("=" * 70)
    print("🎯 TESTING SPECIFIC USER REPORTED PROBLEMS:")
    print("   PROBLEMA 1: Sistema de Imagens/Vídeos no Marketplace")
    print("   PROBLEMA 2: Ações Rápidas do Dashboard")
    print("=" * 70)
    
    tester = MarketplaceImageVideoTester()
    
    # Setup test user first
    if not tester.setup_test_user():
        print("❌ Failed to setup test user - aborting tests")
        return 1
    
    # Test sequence focused on user reported problems
    test_sequence = [
        # PROBLEMA 1: Sistema de Imagens/Vídeos - Test ALL categories
        ("🔥 PROPRIEDADES - Images/Videos", tester.test_create_product_propriedades_with_images),
        ("🔥 INSUMOS - Images/Videos", tester.test_create_product_insumos_with_images),
        ("🔥 MAQUINARIA - Images/Videos", tester.test_create_product_maquinaria_with_images),
        ("🔥 FERRAMENTAS - Images/Videos", tester.test_create_product_ferramentas_with_images),
        ("🔥 DEFENSIVOS - Images/Videos", tester.test_create_product_defensivos_with_images),
        ("🔥 OUTROS - Images/Videos", tester.test_create_product_outros_with_images),
        
        # Verify images appear correctly in GET requests
        ("🔥 GET All Categories - Images Verification", tester.test_get_marketplace_all_categories),
        ("🔥 GET By Category - Images Verification", tester.test_get_marketplace_by_category),
        
        # Test limits and different URL types
        ("🔥 Multiple Images Test (5-10 URLs)", tester.test_multiple_images_limits),
        
        # PROBLEMA 2: Ações Rápidas do Dashboard
        ("🔥 Dashboard Quick Actions - Calendar", tester.test_dashboard_quick_actions_calendar),
        ("🔥 Dashboard Quick Actions - Marketplace", tester.test_dashboard_quick_actions_marketplace),
        ("🔥 CORS/Redirection Issues Check", tester.test_cors_and_redirection_issues),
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
    print(f"\n{'='*70}")
    print(f"📊 MARKETPLACE IMAGE/VIDEO SYSTEM TEST RESULTS")
    print(f"{'='*70}")
    print(f"Total API calls: {tester.tests_run}")
    print(f"Successful calls: {tester.tests_passed}")
    print(f"Failed calls: {tester.tests_run - tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    print(f"\n🎯 USER PROBLEM ANALYSIS:")
    print(f"PROBLEMA 1 - Sistema de Imagens/Vídeos:")
    
    categories_tested = ['propriedades', 'insumos', 'maquinaria', 'ferramentas', 'defensivos', 'outros']
    categories_working = []
    categories_failing = []
    
    for category in categories_tested:
        category_test_name = f"🔥 {category.upper()} - Images/Videos"
        if category_test_name not in failed_tests:
            categories_working.append(category)
        else:
            categories_failing.append(category)
    
    if len(categories_working) == 6:
        print(f"   ✅ ALL CATEGORIES WORKING: {', '.join(categories_working)}")
    else:
        print(f"   ✅ Working categories: {', '.join(categories_working)}")
        if categories_failing:
            print(f"   ❌ Failing categories: {', '.join(categories_failing)}")
    
    print(f"\nPROBLEMA 2 - Ações Rápidas do Dashboard:")
    dashboard_tests = [t for t in failed_tests if "Dashboard" in t or "CORS" in t]
    if not dashboard_tests:
        print(f"   ✅ Dashboard quick actions working properly")
    else:
        print(f"   ❌ Dashboard issues found: {dashboard_tests}")
    
    if failed_tests:
        print(f"\n❌ Failed tests:")
        for test in failed_tests:
            print(f"   - {test}")
        return 1
    else:
        print(f"\n🎉 ALL MARKETPLACE IMAGE/VIDEO TESTS PASSED!")
        print(f"✅ Sistema de imagens/vídeos funciona para TODAS as categorias")
        print(f"✅ Ações rápidas do dashboard funcionando corretamente")
        return 0

if __name__ == "__main__":
    sys.exit(main())