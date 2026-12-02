from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nickname: str | None
    avatar_url: str | None
    created_at: datetime


class UserUpdate(BaseModel):
    nickname: str | None = Field(default=None, max_length=40)

    @field_validator("nickname")
    @classmethod
    def trim_nickname(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("昵称不能为空")
        return value
