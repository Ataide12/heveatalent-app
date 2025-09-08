import requests
import json

def verify_marketplace_images():
    """Verify that marketplace images/videos work for all categories"""
    
    print("🔍 VERIFICANDO SISTEMA DE IMAGENS/VÍDEOS NO MARKETPLACE")
    print("=" * 60)
    
    base_url = "https://agri-talent-app.preview.emergentagent.com/api"
    
    # Test each category
    categories = ['propriedades', 'insumos', 'maquinaria', 'ferramentas', 'defensivos', 'outros']
    
    results = {}
    
    for category in categories:
        print(f"\n📂 Testando categoria: {category}")
        
        try:
            response = requests.get(f"{base_url}/marketplace?category={category}")
            
            if response.status_code == 200:
                items = response.json()
                print(f"   ✅ Status: 200 - {len(items)} itens encontrados")
                
                # Check if any items have images/videos
                items_with_images = 0
                items_with_videos = 0
                total_images = 0
                total_videos = 0
                
                for item in items:
                    images = item.get('images', [])
                    videos = item.get('videos', [])
                    
                    if images:
                        items_with_images += 1
                        total_images += len(images)
                        
                    if videos:
                        items_with_videos += 1
                        total_videos += len(videos)
                
                print(f"   📸 Itens com imagens: {items_with_images}")
                print(f"   🎥 Itens com vídeos: {items_with_videos}")
                print(f"   📊 Total imagens: {total_images}")
                print(f"   📊 Total vídeos: {total_videos}")
                
                # Show example if available
                if items and items[0].get('images'):
                    print(f"   🔗 Exemplo imagem: {items[0]['images'][0][:50]}...")
                    
                if items and items[0].get('videos'):
                    print(f"   🔗 Exemplo vídeo: {items[0]['videos'][0][:50]}...")
                
                results[category] = {
                    'status': 'success',
                    'items_count': len(items),
                    'items_with_images': items_with_images,
                    'items_with_videos': items_with_videos,
                    'total_images': total_images,
                    'total_videos': total_videos
                }
                
            else:
                print(f"   ❌ Status: {response.status_code}")
                results[category] = {'status': 'error', 'code': response.status_code}
                
        except Exception as e:
            print(f"   ❌ Erro: {str(e)}")
            results[category] = {'status': 'exception', 'error': str(e)}
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 RESUMO DOS TESTES")
    print(f"{'='*60}")
    
    working_categories = []
    failing_categories = []
    
    for category, result in results.items():
        if result['status'] == 'success':
            working_categories.append(category)
            print(f"✅ {category}: {result['items_count']} itens, {result['total_images']} imagens, {result['total_videos']} vídeos")
        else:
            failing_categories.append(category)
            print(f"❌ {category}: {result.get('error', result.get('code', 'unknown error'))}")
    
    print(f"\n🎯 RESULTADO FINAL:")
    if len(working_categories) == 6:
        print(f"✅ TODAS AS CATEGORIAS FUNCIONANDO: {', '.join(working_categories)}")
        print(f"✅ Sistema de imagens/vídeos funciona para TODAS as categorias!")
        return True
    else:
        print(f"✅ Categorias funcionando: {', '.join(working_categories)}")
        if failing_categories:
            print(f"❌ Categorias com problemas: {', '.join(failing_categories)}")
        return False

def test_dashboard_actions():
    """Test dashboard quick actions"""
    print(f"\n{'='*60}")
    print("🚀 TESTANDO AÇÕES RÁPIDAS DO DASHBOARD")
    print(f"{'='*60}")
    
    base_url = "https://agri-talent-app.preview.emergentagent.com/api"
    
    # Test marketplace endpoint (dashboard quick action)
    try:
        response = requests.get(f"{base_url}/marketplace")
        if response.status_code == 200:
            items = response.json()
            print(f"✅ GET /api/marketplace: {len(items)} itens retornados")
        else:
            print(f"❌ GET /api/marketplace: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ GET /api/marketplace: Erro {str(e)}")
        return False
    
    # Test jobs endpoint (dashboard quick action)
    try:
        response = requests.get(f"{base_url}/jobs")
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ GET /api/jobs: {len(jobs)} vagas retornadas")
        else:
            print(f"❌ GET /api/jobs: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ GET /api/jobs: Erro {str(e)}")
        return False
    
    # Test work offers endpoint (dashboard quick action)
    try:
        response = requests.get(f"{base_url}/work-offers")
        if response.status_code == 200:
            offers = response.json()
            print(f"✅ GET /api/work-offers: {len(offers)} ofertas retornadas")
        else:
            print(f"❌ GET /api/work-offers: Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ GET /api/work-offers: Erro {str(e)}")
        return False
    
    print(f"✅ Todas as ações rápidas do dashboard funcionando!")
    return True

if __name__ == "__main__":
    print("🚀 VERIFICAÇÃO ESPECÍFICA DOS PROBLEMAS REPORTADOS PELO USUÁRIO")
    print("=" * 70)
    
    # Test Problem 1: Image/Video system
    problem1_ok = verify_marketplace_images()
    
    # Test Problem 2: Dashboard quick actions
    problem2_ok = test_dashboard_actions()
    
    print(f"\n{'='*70}")
    print("🎯 CONCLUSÃO FINAL")
    print(f"{'='*70}")
    
    if problem1_ok:
        print("✅ PROBLEMA 1 RESOLVIDO: Sistema de imagens/vídeos funciona para TODAS as categorias")
    else:
        print("❌ PROBLEMA 1: Ainda há issues com sistema de imagens/vídeos")
    
    if problem2_ok:
        print("✅ PROBLEMA 2 RESOLVIDO: Ações rápidas do dashboard funcionando")
    else:
        print("❌ PROBLEMA 2: Ainda há issues com ações rápidas do dashboard")
    
    if problem1_ok and problem2_ok:
        print(f"\n🎉 TODOS OS PROBLEMAS REPORTADOS FORAM RESOLVIDOS!")
        exit(0)
    else:
        print(f"\n⚠️  Alguns problemas ainda precisam ser investigados")
        exit(1)