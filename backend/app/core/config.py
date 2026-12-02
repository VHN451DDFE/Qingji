import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    is_vercel: bool = os.getenv("VERCEL", "").lower() in {"1", "true"}
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./qingji.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "")
    token_expire_minutes: int = int(os.getenv("TOKEN_EXPIRE_MINUTES", "10080"))
    wechat_app_id: str = os.getenv("WECHAT_APP_ID", "")
    wechat_app_secret: str = os.getenv("WECHAT_APP_SECRET", "")
    cors_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "").split(",")
        if origin.strip()
    )


settings = Settings()

if settings.is_vercel:
    if not settings.database_url.startswith("mysql+pymysql://"):
        raise RuntimeError(
            "Vercel requires DATABASE_URL to use mysql+pymysql and an external MySQL database"
        )
    if len(settings.jwt_secret) < 32:
        raise RuntimeError("Vercel requires JWT_SECRET to contain at least 32 characters")
