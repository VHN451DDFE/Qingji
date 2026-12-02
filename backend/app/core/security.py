from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException, status

from app.core.config import settings


ALGORITHM = "HS256"


def create_access_token(user_id: int) -> tuple[str, int]:
    if len(settings.jwt_secret) < 32:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务端 JWT_SECRET 未配置或长度不足 32 位",
        )
    expires_in = settings.token_expire_minutes * 60
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
    token = jwt.encode(
        {"sub": str(user_id), "exp": expires_at}, settings.jwt_secret, algorithm=ALGORITHM
    )
    return token, expires_in


def decode_access_token(token: str) -> int:
    if len(settings.jwt_secret) < 32:
        raise HTTPException(status_code=503, detail="服务端认证配置不可用")
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录") from exc
