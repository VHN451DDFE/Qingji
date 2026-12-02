from pydantic import BaseModel, Field

from app.schemas.user import UserRead


class WechatLoginRequest(BaseModel):
    code: str = Field(min_length=1, max_length=256)


class LoginData(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserRead
