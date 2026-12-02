from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import repositories
from app.core.config import settings
from app.core.security import create_access_token
from app.models import Habit, HabitRecord, Note, Task, User
from app.schemas.habit import HabitCreate, HabitUpdate
from app.schemas.note import NoteCreate, NoteUpdate
from app.schemas.task import TaskCreate, TaskUpdate
from app.schemas.user import UserUpdate


BUSINESS_TZ = ZoneInfo("Asia/Shanghai")


def require_owned(value, description: str):
    if value is None:
        raise HTTPException(status_code=404, detail=f"{description}不存在")
    return value


def login_user(session: Session, openid: str) -> tuple[str, int, User]:
    user = repositories.get_user_by_openid(session, openid)
    if user is None:
        user = User(openid=openid)
        session.add(user)
        try:
            session.flush()
        except IntegrityError:
            session.rollback()
            user = repositories.get_user_by_openid(session, openid)
            if user is None:
                raise
    if user.status != "active":
        raise HTTPException(status_code=403, detail="账号不可用")
    token, expires_in = create_access_token(user.id)
    session.commit()
    session.refresh(user)
    return token, expires_in, user


def update_user(session: Session, user: User, update: UserUpdate) -> User:
    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    session.commit()
    session.refresh(user)
    return user


def create_task(session: Session, user_id: int, values: TaskCreate) -> Task:
    fields = values.model_dump()
    fields["due_date"] = _utc_datetime(fields["due_date"])
    task = Task(user_id=user_id, **fields)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def update_task(session: Session, user_id: int, task_id: int, values: TaskUpdate) -> Task:
    task = require_owned(repositories.get_task(session, user_id, task_id), "任务")
    fields = values.model_dump(exclude_unset=True)
    if "due_date" in fields:
        fields["due_date"] = _utc_datetime(fields["due_date"])
    for field, value in fields.items():
        setattr(task, field, value)
    session.commit()
    session.refresh(task)
    return task


def set_task_completed(session: Session, user_id: int, task_id: int, completed: bool) -> Task:
    task = require_owned(repositories.get_task(session, user_id, task_id), "任务")
    task.status = "completed" if completed else "pending"
    task.completed_at = datetime.now(timezone.utc) if completed else None
    session.commit()
    session.refresh(task)
    return task


def delete_task(session: Session, user_id: int, task_id: int) -> None:
    task = require_owned(repositories.get_task(session, user_id, task_id), "任务")
    session.delete(task)
    session.commit()


def current_streak(record_dates: list[date], today: date | None = None) -> int:
    dates = set(record_dates)
    current_day = today or datetime.now(BUSINESS_TZ).date()
    if current_day not in dates:
        current_day -= timedelta(days=1)
    if current_day not in dates:
        return 0
    streak = 0
    while current_day in dates:
        streak += 1
        current_day -= timedelta(days=1)
    return streak


def habit_read_values(session: Session, user_id: int, habit: Habit) -> dict:
    dates = repositories.list_habit_record_dates(session, user_id, habit.id)
    today = datetime.now(BUSINESS_TZ).date()
    return {
        "total_checkins": len(dates),
        "current_streak": current_streak(dates, today),
        "checked_in_today": today in dates,
    }


def create_habit(session: Session, user_id: int, values: HabitCreate) -> Habit:
    habit = Habit(user_id=user_id, **values.model_dump())
    session.add(habit)
    session.commit()
    session.refresh(habit)
    return habit


def update_habit(session: Session, user_id: int, habit_id: int, values: HabitUpdate) -> Habit:
    habit = require_owned(repositories.get_habit(session, user_id, habit_id), "习惯")
    for field, value in values.model_dump(exclude_unset=True).items():
        setattr(habit, field, value)
    session.commit()
    session.refresh(habit)
    return habit


def delete_habit(session: Session, user_id: int, habit_id: int) -> None:
    habit = require_owned(repositories.get_habit(session, user_id, habit_id), "习惯")
    habit.is_active = False
    habit.deleted_at = datetime.now(timezone.utc)
    session.commit()


def check_in_habit(session: Session, user_id: int, habit_id: int) -> HabitRecord:
    habit = require_owned(repositories.get_habit(session, user_id, habit_id), "习惯")
    today = datetime.now(BUSINESS_TZ).date()
    existing = repositories.get_habit_record(session, habit.id, today)
    if existing is not None:
        return existing
    record = HabitRecord(habit_id=habit.id, user_id=user_id, record_date=today)
    session.add(record)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        existing = repositories.get_habit_record(session, habit.id, today)
        if existing is None:
            raise
        return existing
    session.refresh(record)
    return record


def cancel_habit_check_in(session: Session, user_id: int, habit_id: int) -> None:
    habit = require_owned(repositories.get_habit(session, user_id, habit_id), "习惯")
    today = datetime.now(BUSINESS_TZ).date()
    record = repositories.get_habit_record(session, habit.id, today)
    if record is not None:
        session.delete(record)
        session.commit()


def create_note(session: Session, user_id: int, values: NoteCreate) -> Note:
    note = Note(user_id=user_id, **values.model_dump())
    session.add(note)
    session.commit()
    session.refresh(note)
    return note


def update_note(session: Session, user_id: int, note_id: int, values: NoteUpdate) -> Note:
    note = require_owned(repositories.get_note(session, user_id, note_id), "笔记")
    for field, value in values.model_dump(exclude_unset=True).items():
        setattr(note, field, value)
    note.updated_at = datetime.now(timezone.utc)
    session.commit()
    session.refresh(note)
    return note


def delete_note(session: Session, user_id: int, note_id: int) -> None:
    note = require_owned(repositories.get_note(session, user_id, note_id), "笔记")
    note.deleted_at = datetime.now(timezone.utc)
    session.commit()


def _local_date(value: datetime) -> date:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(BUSINESS_TZ).date()


def _utc_datetime(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=BUSINESS_TZ)
    return value.astimezone(timezone.utc)


def statistics_overview(session: Session, user_id: int) -> dict:
    total_tasks, completed_tasks = repositories.get_task_counts(session, user_id)
    total_checkins = repositories.count_habit_records(session, user_id)
    task_days: dict[date, int] = {}
    habit_days: dict[date, int] = {}
    for completed_at in repositories.list_completed_task_times(session, user_id):
        day = _local_date(completed_at)
        task_days[day] = task_days.get(day, 0) + 1
    records = repositories.list_user_habit_records(session, user_id)
    active_habits = repositories.list_habits(session, user_id)
    for record in records:
        habit_days[record.record_date] = habit_days.get(record.record_date, 0) + 1
    current = datetime.now(BUSINESS_TZ).date()
    trend_days = [current - timedelta(days=offset) for offset in range(6, -1, -1)]
    streaks = [
        current_streak(repositories.list_habit_record_dates(session, user_id, habit.id), current)
        for habit in active_habits
    ]
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": total_tasks - completed_tasks,
        "task_completion_rate": round(completed_tasks / total_tasks * 100, 1) if total_tasks else 0.0,
        "total_checkins": total_checkins,
        "current_streak": max(streaks, default=0),
        "task_completions_last_7_days": [
            {"date": day.isoformat(), "count": task_days.get(day, 0)} for day in trend_days
        ],
        "habit_checkins_last_7_days": [
            {"date": day.isoformat(), "count": habit_days.get(day, 0)} for day in trend_days
        ],
    }


async def exchange_wechat_code(code: str) -> str:
    import httpx

    if not settings.wechat_app_id or not settings.wechat_app_secret:
        raise HTTPException(status_code=503, detail="服务端微信登录配置未完成")
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                "https://api.weixin.qq.com/sns/jscode2session",
                params={
                    "appid": settings.wechat_app_id,
                    "secret": settings.wechat_app_secret,
                    "js_code": code,
                    "grant_type": "authorization_code",
                },
            )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="微信登录服务暂不可用") from exc
    payload = response.json()
    openid = payload.get("openid")
    if not openid:
        raise HTTPException(status_code=401, detail="微信登录凭证无效或已过期")
    return openid
