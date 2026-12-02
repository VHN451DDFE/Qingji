from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    description: str = Field(default="", max_length=500)
    icon: str = Field(default="check", max_length=20)

    @field_validator("name")
    @classmethod
    def trim_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("习惯名称不能为空")
        return value


class HabitUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=60)
    description: str | None = Field(default=None, max_length=500)
    icon: str | None = Field(default=None, max_length=20)

    @model_validator(mode="before")
    @classmethod
    def reject_null_fields(cls, values):
        if isinstance(values, dict):
            for field in ("name", "description", "icon"):
                if field in values and values[field] is None:
                    raise ValueError(f"{field} 不能为 null")
        return values

    @field_validator("name")
    @classmethod
    def trim_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("习惯名称不能为空")
        return value


class HabitRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    icon: str
    is_active: bool
    created_at: datetime
    total_checkins: int = 0
    current_streak: int = 0
    checked_in_today: bool = False


class HabitRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    record_date: date
    created_at: datetime
