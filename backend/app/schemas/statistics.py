from pydantic import BaseModel


class DailyCount(BaseModel):
    date: str
    count: int


class Overview(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    task_completion_rate: float
    total_checkins: int
    current_streak: int
    task_completions_last_7_days: list[DailyCount]
    habit_checkins_last_7_days: list[DailyCount]
