import os

class Settings:
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://fortune_admin:Fortune2026Secure@fortune-db:5432/fortune_db"
    )
    JWT_SECRET: str = os.getenv("JWT_SECRET", "FortuneJWTSecret2026ChangeInProduction")

settings = Settings()
