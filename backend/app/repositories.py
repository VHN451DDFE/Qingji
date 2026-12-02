from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import Habit, HabitRecord, Note, Task, User


def get_user(session: Session, user_id: int) -> User | None:
    return session.get(User, user_id)


def get_user_by_openid(session: Session, openid: str) -> User | None:
    return session.scalar(select(User).where(User.openid == openid))


def list_tasks(
    session: Session,
    user_id: int,
    status_filter: str | None,
    due_on: date | None = None,
) -> list[Task]:
    query = select(Task).where(Task.user_id == user_id)
    if status_filter:
        query = query.where(Task.status == status_filter)
    if due_on:
        local_zone = ZoneInfo("Asia/Shanghai")
        start = datetime.combine(due_on, datetime.min.time(), local_zone).astimezone(timezone.utc)
        end = (datetime.combine(due_on, datetime.min.time(), local_zone) + timedelta(days=1)).astimezone(timezone.utc)
        query = query.where(Task.due_date >= start, Task.due_date < end)
    query = query.order_by(Task.status, Task.due_date.is_(None), Task.due_date, Task.created_at.desc())
    return list(session.scalars(query))


def get_task(session: Session, user_id: int, task_id: int) -> Task | None:
    return session.scalar(select(Task).where(Task.id == task_id, Task.user_id == user_id))


def list_habits(session: Session, user_id: int) -> list[Habit]:
    query = select(Habit).where(
        Habit.user_id == user_id, Habit.is_active.is_(True), Habit.deleted_at.is_(None)
    ).order_by(Habit.created_at)
    return list(session.scalars(query))


def get_habit(session: Session, user_id: int, habit_id: int) -> Habit | None:
    return session.scalar(select(Habit).where(
        Habit.id == habit_id,
        Habit.user_id == user_id,
        Habit.is_active.is_(True),
        Habit.deleted_at.is_(None),
    ))


def get_habit_record(session: Session, habit_id: int, record_date: date) -> HabitRecord | None:
    return session.scalar(select(HabitRecord).where(
        HabitRecord.habit_id == habit_id, HabitRecord.record_date == record_date
    ))


def list_habit_record_dates(session: Session, user_id: int, habit_id: int) -> list[date]:
    query = select(HabitRecord.record_date).where(
        HabitRecord.user_id == user_id, HabitRecord.habit_id == habit_id
    ).order_by(HabitRecord.record_date.desc())
    return list(session.scalars(query))


def list_notes(session: Session, user_id: int, search: str | None) -> list[Note]:
    query = select(Note).where(Note.user_id == user_id, Note.deleted_at.is_(None))
    if search:
        term = f"%{search.strip()}%"
        query = query.where(or_(Note.title.ilike(term), Note.content.ilike(term)))
    query = query.order_by(Note.updated_at.desc(), Note.id.desc())
    return list(session.scalars(query))


def get_note(session: Session, user_id: int, note_id: int) -> Note | None:
    return session.scalar(select(Note).where(
        Note.id == note_id, Note.user_id == user_id, Note.deleted_at.is_(None)
    ))


def get_task_counts(session: Session, user_id: int) -> tuple[int, int]:
    total = session.scalar(select(func.count(Task.id)).where(Task.user_id == user_id)) or 0
    completed = session.scalar(select(func.count(Task.id)).where(
        Task.user_id == user_id, Task.status == "completed"
    )) or 0
    return total, completed


def list_completed_task_times(session: Session, user_id: int) -> list[datetime]:
    query = select(Task.completed_at).where(
        Task.user_id == user_id, Task.status == "completed", Task.completed_at.is_not(None)
    )
    return list(session.scalars(query))


def count_habit_records(session: Session, user_id: int) -> int:
    return session.scalar(select(func.count(HabitRecord.id)).where(
        HabitRecord.user_id == user_id
    )) or 0


def list_user_habit_records(session: Session, user_id: int) -> list[HabitRecord]:
    return list(session.scalars(select(HabitRecord).where(HabitRecord.user_id == user_id)))
