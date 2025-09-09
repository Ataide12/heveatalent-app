# HeveaTalent - Railway Deployment Configuration
"""
Este arquivo prepara o backend HeveaTalent para deploy no Railway
"""

# Configurações necessárias para o Railway
railway_config = {
    "app_name": "heveatalent-backend",
    "python_version": "3.11",
    "port": 8001,
    "build_command": "pip install -r requirements.txt",
    "start_command": "uvicorn server:app --host 0.0.0.0 --port $PORT",
    "environment_vars": {
        "MONGO_URL": "mongodb+srv://",  # Será configurado no Railway
        "DB_NAME": "heveatalent_production",
        "CORS_ORIGINS": "*",
        "PIX_PROVIDER": "pagbrasil",
        "PAGBRASIL_API_KEY": "sandbox_test_key_123",
        "PAGBRASIL_SECRET_KEY": "sandbox_secret_key_456", 
        "PAGBRASIL_WEBHOOK_SECRET": "webhook_secret_789",
        "PIX_SANDBOX_MODE": "true"
    }
}

print("🚀 Railway Backend Configuration Ready!")
print(f"App Name: {railway_config['app_name']}")
print(f"Python Version: {railway_config['python_version']}")
print(f"Port: {railway_config['port']}")
print("✅ Configuração pronta para deploy!")