from app.core.config import settings

print(f"✅ App: {settings.APP_NAME} v{settings.APP_VERSION}")
print(f"🌍 Ambiente: {settings.ENVIRONMENT}")
print(f"🗄️  Database: {settings.DATABASE_URL}")
print(f"🧠 Redis: {settings.REDIS_URL}")
print(f"🔐 Secret key (primeiros 10 chars): {settings.SECRET_KEY[:10]}...")
print(f"🚀 Is production? {settings.is_production}")
