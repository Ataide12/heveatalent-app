# 🚀 HeveaTalent - Guia de Deployment e Publicação

## 📱 OPÇÕES DE PUBLICAÇÃO E TESTE

### 1. 🌐 **PWA (Progressive Web App) - RECOMENDADO**
O HeveaTalent está configurado como PWA, funcionando como app nativo:

**Vantagens:**
- ✅ Funciona em Android e iOS
- ✅ Instala como app real
- ✅ Funciona offline (parcialmente)
- ✅ Notificações push
- ✅ Sem taxa de publicação
- ✅ Deploy imediato

**Como testar:**
1. Acesse no celular: `https://sua-url.com`
2. Chrome/Safari mostrará "Instalar App"
3. App será instalado na tela inicial

### 2. 📦 **Google Play Store (Android)**

**Pré-requisitos:**
- Conta Google Play Developer ($25 taxa única)
- App em formato APK/AAB

**Processo com PWABuilder:**
```bash
# 1. Acesse https://www.pwa-builder.com/
# 2. Cole a URL do app: https://sua-url.com
# 3. Clique "Start" → Analisar
# 4. Vá em "Publish" → "Android"
# 5. Download do APK gerado
# 6. Upload na Play Console
```

### 3. 🍎 **Apple App Store (iOS)**

**Pré-requisitos:**
- Apple Developer Account ($99/ano)
- macOS + Xcode

**Processo:**
- Usar PWABuilder ou Capacitor
- Gerar IPA para iOS
- Upload via App Store Connect

### 4. 🔧 **Capacitor (Hybrid App)**

Converter para app nativo híbrido:

```bash
# Instalar Capacitor
npm install @capacitor/core @capacitor/cli
npm install @capacitor/android @capacitor/ios

# Configurar
npx cap init HeveaTalent com.hevea.talent
npx cap add android
npx cap add ios

# Build
npm run build
npx cap sync
npx cap open android
```

## 🛠️ **CONFIGURAÇÃO PARA PRODUÇÃO**

### Backend Production Setup:

1. **Variáveis de Ambiente:**
```env
# .env - PRODUÇÃO
MONGO_URL="mongodb+srv://user:pass@cluster.mongodb.net"
DB_NAME="hevea_production"
CORS_ORIGINS="https://seu-dominio.com"

# PIX - PRODUÇÃO
PIX_SANDBOX_MODE=false
PAGBRASIL_API_KEY="sua_chave_real"
PAGBRASIL_SECRET_KEY="sua_chave_secreta_real"
```

2. **Deploy Backend:**
```bash
# Heroku
heroku create hevea-backend
git push heroku main

# DigitalOcean/AWS/Railway
# Upload via Docker ou Git
```

### Frontend Production Setup:

1. **Configurar .env:**
```env
# frontend/.env - PRODUÇÃO  
REACT_APP_BACKEND_URL="https://hevea-backend.herokuapp.com"
```

2. **Build para Produção:**
```bash
cd frontend
yarn build
# Deploy para Netlify/Vercel/GitHub Pages
```

## 🧪 **AMBIENTES DE TESTE**

### A. **Netlify Deploy (Gratuito)**
```bash
# 1. Conectar GitHub ao Netlify
# 2. Configurar build:
#    Build command: cd frontend && yarn build
#    Publish directory: frontend/build
# 3. Variável: REACT_APP_BACKEND_URL
```

### B. **Vercel Deploy (Gratuito)**
```bash
# 1. Instalar Vercel CLI
npm i -g vercel

# 2. Deploy
cd frontend
vercel --prod

# 3. Configurar env vars no dashboard
```

### C. **Railway Deploy (Backend+Frontend)**
```bash
# 1. Conectar GitHub ao Railway  
# 2. Deploy automático
# 3. Configurar env vars
```

## 📊 **MONITORAMENTO EM PRODUÇÃO**

### 1. **Analytics Implementar:**
- Google Analytics 4
- Hotjar (heatmaps)
- Sentry (error tracking)

### 2. **Métricas PIX:**
- Dashboard de receitas
- Conversão Featured Listings
- Retenção de usuários

### 3. **Performance:**
- PageSpeed Insights
- Web Vitals
- Uptime monitoring

## 🔄 **PIPELINE DE DEPLOY**

### GitHub Actions (.github/workflows/deploy.yml):
```yaml
name: Deploy HeveaTalent
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy Backend
        run: |
          # Deploy para Heroku/Railway
      - name: Deploy Frontend  
        run: |
          # Build e deploy para Netlify
```

## 💡 **RECOMENDAÇÕES PARA TESTE**

### 1. **Teste Inicial (PWA):**
- Deploy frontend → Netlify
- Deploy backend → Railway/Heroku
- Testar como PWA no mobile
- Coletar feedback usuários

### 2. **Após Validação:**
- Converter para app nativo (Capacitor)
- Publicar Google Play
- Considerar App Store

### 3. **Dados de Teste:**
- Use script cleanup_database.py
- Mantenha apenas dados demo
- Reset periódico do banco

## 🔐 **SEGURANÇA PRODUÇÃO**

1. **HTTPS obrigatório**
2. **Rate limiting**
3. **Validação input**
4. **Backup automático MongoDB**
5. **Logs estruturados**

## 📞 **SUPORTE TÉCNICO**

Para implementar deploy:
1. Defina plataforma preferida
2. Configure domínio próprio
3. Teste PWA primeiro
4. Considere app stores depois

**URLs de teste atuais:**
- Backend: http://localhost:8001
- Frontend: http://localhost:3000
- PWA: Funcional (manifesto configurado)