#!/usr/bin/env python3
"""
HeveaTalent - Deploy Setup for Public Testing
Configura PWA para teste público e prepara monetização expandida
"""

import json
import os
from pathlib import Path

class DeploySetup:
    def __init__(self):
        self.frontend_path = Path("/app/frontend")
        self.backend_path = Path("/app/backend")
        
    def setup_pwa_manifest(self):
        """Configure PWA manifest for public testing"""
        print("📱 Configurando PWA para teste público...")
        
        # Enhanced PWA manifest
        manifest = {
            "name": "HeveaTalent - Heveicultura Profissional",
            "short_name": "HeveaTalent",
            "description": "Plataforma completa para heveicultura: calendário de sangria, marketplace agrícola e gestão profissional de seringueiras",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#2D5016",
            "theme_color": "#2D5016",
            "orientation": "portrait-primary",
            "scope": "/",
            "lang": "pt-BR",
            "dir": "ltr",
            "categories": ["agriculture", "productivity", "business"],
            "icons": [
                {
                    "src": "/icon-192x192.png",
                    "sizes": "192x192",
                    "type": "image/png",
                    "purpose": "any maskable"
                },
                {
                    "src": "/icon-512x512.png", 
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "any maskable"
                }
            ],
            "screenshots": [
                {
                    "src": "/screenshot-mobile.png",
                    "sizes": "375x812",
                    "type": "image/png",
                    "label": "Calendário de Sangria"
                },
                {
                    "src": "/screenshot-desktop.png",
                    "sizes": "1920x1080", 
                    "type": "image/png",
                    "label": "Dashboard HeveaTalent"
                }
            ],
            "shortcuts": [
                {
                    "name": "Calendário Sangria",
                    "short_name": "Calendário",
                    "description": "Acessar calendário de sangria",
                    "url": "/?tab=calendar",
                    "icons": [{"src": "/icon-192x192.png", "sizes": "192x192"}]
                },
                {
                    "name": "Marketplace",
                    "short_name": "Marketplace", 
                    "description": "Ver produtos agrícolas",
                    "url": "/?tab=marketplace",
                    "icons": [{"src": "/icon-192x192.png", "sizes": "192x192"}]
                }
            ]
        }
        
        # Save manifest
        manifest_path = self.frontend_path / "public" / "manifest.json"
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
            
        print("   ✅ PWA manifest atualizado")
        
    def setup_service_worker(self):
        """Setup service worker for offline functionality"""
        print("🔧 Configurando Service Worker...")
        
        sw_content = '''
// HeveaTalent Service Worker
const CACHE_NAME = 'hevea-talent-v1.0.0';
const urlsToCache = [
  '/',
  '/static/js/bundle.js',
  '/static/css/main.css',
  '/manifest.json',
  '/icon-192x192.png',
  '/icon-512x512.png'
];

// Install
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => {
        console.log('HeveaTalent: Cache aberto');
        return cache.addAll(urlsToCache);
      })
  );
});

// Fetch
self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        // Cache hit - return response
        if (response) {
          return response;
        }
        return fetch(event.request);
      }
    )
  );
});

// Background sync for offline actions
self.addEventListener('sync', event => {
  if (event.tag === 'background-sync') {
    event.waitUntil(doBackgroundSync());
  }
});

async function doBackgroundSync() {
  console.log('HeveaTalent: Sincronização em background');
}

// Push notifications
self.addEventListener('push', event => {
  const options = {
    body: event.data.text(),
    icon: '/icon-192x192.png',
    badge: '/icon-192x192.png',
    tag: 'hevea-notification'
  };
  
  event.waitUntil(
    self.registration.showNotification('HeveaTalent', options)
  );
});
'''
        
        sw_path = self.frontend_path / "public" / "sw.js"
        with open(sw_path, 'w', encoding='utf-8') as f:
            f.write(sw_content)
            
        print("   ✅ Service Worker configurado")
        
    def setup_netlify_config(self):
        """Setup Netlify deployment configuration"""
        print("🌐 Configurando Netlify deploy...")
        
        # Netlify redirects
        redirects = '''
# HeveaTalent Netlify Configuration
/*    /index.html   200

# Security headers
/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  X-XSS-Protection: 1; mode=block
  Referrer-Policy: strict-origin-when-cross-origin
'''
        
        redirects_path = self.frontend_path / "public" / "_redirects"
        with open(redirects_path, 'w') as f:
            f.write(redirects)
            
        # Netlify config
        config = {
            "build": {
                "command": "cd frontend && yarn build",
                "publish": "frontend/build",
                "environment": {
                    "NODE_VERSION": "18",
                    "YARN_VERSION": "1.22.19"
                }
            },
            "headers": [
                {
                    "for": "/sw.js",
                    "values": {
                        "Cache-Control": "no-cache"
                    }
                },
                {
                    "for": "/manifest.json",
                    "values": {
                        "Content-Type": "application/manifest+json"
                    }
                }
            ]
        }
        
        config_path = Path("/app") / "netlify.toml"
        with open(config_path, 'w') as f:
            f.write(f"""
[build]
  command = "cd frontend && yarn build"
  publish = "frontend/build"

[build.environment]
  NODE_VERSION = "18"
  YARN_VERSION = "1.22.19"

[[headers]]
  for = "/sw.js"
  [headers.values]
    Cache-Control = "no-cache"

[[headers]]
  for = "/manifest.json"
  [headers.values]
    Content-Type = "application/manifest+json"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
""")
        
        print("   ✅ Netlify configurado")
        
    def create_deployment_guide(self):
        """Create step-by-step deployment guide"""
        print("📋 Criando guia de deploy...")
        
        guide = '''
# 🚀 HeveaTalent - Deploy PWA (Teste Público)

## ⚡ DEPLOY RÁPIDO (15 minutos)

### 1. 🖥️ BACKEND (Railway - Grátis)
```bash
# 1. Acesse railway.app
# 2. Conecte seu GitHub
# 3. "New Project" → "Deploy from GitHub repo"
# 4. Selecione repositório HeveaTalent
# 5. Configure variáveis:
#    MONGO_URL = mongodb+srv://...
#    DB_NAME = hevea_production
#    PIX_SANDBOX_MODE = true
# 6. Deploy automático!
```

### 2. 🌐 FRONTEND (Netlify - Grátis)
```bash
# 1. Acesse netlify.com
# 2. "New site from Git"
# 3. Conecte GitHub → Selecione repo
# 4. Build settings:
#    Build command: cd frontend && yarn build
#    Publish directory: frontend/build
# 5. Variável de ambiente:
#    REACT_APP_BACKEND_URL = https://seu-backend.railway.app
# 6. Deploy!
```

### 3. 📱 TESTE PWA
```bash
# 1. Acesse: https://seu-app.netlify.app
# 2. No mobile Chrome: "Instalar app"
# 3. App aparece na tela inicial!
# 4. Funciona offline (parcialmente)
```

## 🎯 DADOS DEMO CRIADOS:
- 👤 proprietario@hevea.demo / senha: demo123
- 👤 profissional@hevea.demo / senha: demo123  
- 🛒 6 produtos (1 por categoria)
- 📅 1 propriedade com registros
- 💼 1 vaga + 1 oferta

## 📊 MONITORAMENTO:
- Netlify Analytics (grátis)
- Railway metrics (grátis)
- Google Analytics (adicionar depois)

## 🔄 ATUALIZAÇÕES:
- Git push → Deploy automático
- Netlify: Frontend atualiza
- Railway: Backend atualiza

## 💡 PRÓXIMOS PASSOS:
1. Testar PWA público (2 semanas)
2. Coletar feedback usuários
3. Implementar monetização expandida
4. Considerar Play Store
'''
        
        guide_path = Path("/app") / "DEPLOY_QUICK_GUIDE.md"
        with open(guide_path, 'w', encoding='utf-8') as f:
            f.write(guide)
            
        print("   ✅ Guia de deploy criado")
        
    def run_setup(self):
        """Execute complete PWA setup"""
        print("🎯 Configurando HeveaTalent para teste público...")
        print("=" * 50)
        
        self.setup_pwa_manifest()
        self.setup_service_worker()
        self.setup_netlify_config()
        self.create_deployment_guide()
        
        print("=" * 50)
        print("✅ PWA configurado com sucesso!")
        print("\n🚀 Próximos passos:")
        print("1. Deploy backend → Railway")
        print("2. Deploy frontend → Netlify")
        print("3. Testar PWA no mobile")
        print("4. Compartilhar com usuários beta")

if __name__ == "__main__":
    setup = DeploySetup()
    setup.run_setup()