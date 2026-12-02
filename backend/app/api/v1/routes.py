from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app import repositories, services
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models import HabitRecord, User
from app.schemas.auth import LoginData, WechatLoginRequest
from app.schemas.habit import HabitCreate, HabitRead, HabitRecordRead, HabitUpdate
from app.schemas.note import NoteCreate, NoteRead, NoteUpdate
from app.schemas.statistics import Overview
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.schemas.user import UserRead, UserUpdate


router = APIRouter(prefix="/api/v1")


def success(data, message: str = "success") -> dict:
    return {"code": 0, "message": message, "data": data}


@router.post("/auth/wechat-login")
async def wechat_login(payload: WechatLoginRequest, session: Session = Depends(get_db)):
    openid = await services.exchange_wechat_code(payload.code)
    token, expires_in, user = services.login_user(session, openid)
    data = LoginData(access_token=token, expires_in=expires_in, user=user)
    return success(data.model_dump(mode="json"))


@router.get("/users/me")
def get_me(user: User = Depends(get_current_user)):
    return success(UserRead.model_validate(user).model_dump(mode="json"))


@router.patch("/users/me")
def update_me(
    payload: UserUpdate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    updated = services.update_user(session, user, payload)
    return success(UserRead.model_validate(updated).model_dump(mode="json"))


@router.delete("/users/me", status_code=status.HTTP_200_OK)
def delete_me(
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    session.delete(user)
    session.commit()
    return success({"deleted": True})


@router.get("/tasks")
def get_tasks(
    status_filter: Literal["pending", "completed"] | None = Query(default=None, alias="status"),
    due_on: date | None = Query(default=None, alias="due_date"),
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    items = repositories.list_tasks(session, user.id, status_filter, due_on)
    return success([TaskRead.model_validate(item).model_dump(mode="json") for item in items])


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = services.create_task(session, user.id, payload)
    return success(TaskRead.model_validate(task).model_dump(mode="json"))


@router.get("/tasks/{task_id}")
def get_task(
    task_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = services.require_owned(repositories.get_task(session, user.id, task_id), "任务")
    return success(TaskRead.model_validate(task).model_dump(mode="json"))


@router.patch("/tasks/{task_id}")
def update_task(
    task_id: int,
    payload: TaskUpdate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = services.update_task(session, user.id, task_id, payload)
    return success(TaskRead.model_validate(task).model_dump(mode="json"))


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    services.delete_task(session, user.id, task_id)
    return success({"deleted": True})


@router.post("/tasks/{task_id}/complete")
def complete_task(
    task_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = services.set_task_completed(session, user.id, task_id, True)
    return success(TaskRead.model_validate(task).model_dump(mode="json"))


@router.post("/tasks/{task_id}/reopen")
def reopen_task(
    task_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = services.set_task_completed(session, user.id, task_id, False)
    return success(TaskRead.model_validate(task).model_dump(mode="json"))


@router.get("/habits")
def get_habits(
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    items = repositories.list_habits(session, user.id)
    data = []
    for habit in items:
        values = HabitRead.model_validate(habit).model_dump(mode="python")
        values.update(services.habit_read_values(session, user.id, habit))
        data.append(HabitRead(**values).model_dump(mode="json"))
    return success(data)


@router.post("/habits", status_code=status.HTTP_201_CREATED)
def create_habit(
    payload: HabitCreate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    habit = services.create_habit(session, user.id, payload)
    values = HabitRead.model_validate(habit).model_dump(mode="python")
    values.update(services.habit_read_values(session, user.id, habit))
    return success(HabitRead(**values).model_dump(mode="json"))


@router.get("/habits/{habit_id}")
def get_habit(
    habit_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    habit = services.require_owned(repositories.get_habit(session, user.id, habit_id), "习惯")
    values = HabitRead.model_validate(habit).model_dump(mode="python")
    values.update(services.habit_read_values(session, user.id, habit))
    return success(HabitRead(**values).model_dump(mode="json"))


@router.patch("/habits/{habit_id}")
def update_habit(
    habit_id: int,
    payload: HabitUpdate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    habit = services.update_habit(session, user.id, habit_id, payload)
    values = HabitRead.model_validate(habit).model_dump(mode="python")
    values.update(services.habit_read_values(session, user.id, habit))
    return success(HabitRead(**values).model_dump(mode="json"))


@router.delete("/habits/{habit_id}")
def delete_habit(
    habit_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    services.delete_habit(session, user.id, habit_id)
    return success({"deleted": True})


@router.post("/habits/{habit_id}/check-in")
def check_in_habit(
    habit_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    record = services.check_in_habit(session, user.id, habit_id)
    return success(HabitRecordRead.model_validate(record).model_dump(mode="json"))


@router.delete("/habits/{habit_id}/check-in")
def cancel_check_in(
    habit_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    services.cancel_habit_check_in(session, user.id, habit_id)
    return success({"cancelled": True})


@router.get("/habits/{habit_id}/records")
def get_habit_records(
    habit_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    services.require_owned(repositories.get_habit(session, user.id, habit_id), "习惯")
    records = session.query(HabitRecord).filter_by(user_id=user.id, habit_id=habit_id).order_by(
        HabitRecord.record_date.desc()
    ).limit(365).all()
    return success([HabitRecordRead.model_validate(item).model_dump(mode="json") for item in records])


@router.get("/notes")
def get_notes(
    search: str | None = Query(default=None, max_length=100),
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    items = repositories.list_notes(session, user.id, search)
    return success([NoteRead.model_validate(item).model_dump(mode="json") for item in items])


@router.post("/notes", status_code=status.HTTP_201_CREATED)
def create_note(
    payload: NoteCreate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    note = services.create_note(session, user.id, payload)
    return success(NoteRead.model_validate(note).model_dump(mode="json"))


@router.get("/notes/{note_id}")
def get_note(
    note_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    note = services.require_owned(repositories.get_note(session, user.id, note_id), "笔记")
    return success(NoteRead.model_validate(note).model_dump(mode="json"))


@router.patch("/notes/{note_id}")
def update_note(
    note_id: int,
    payload: NoteUpdate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    note = services.update_note(session, user.id, note_id, payload)
    return success(NoteRead.model_validate(note).model_dump(mode="json"))


@router.delete("/notes/{note_id}")
def delete_note(
    note_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    services.delete_note(session, user.id, note_id)
    return success({"deleted": True})


@router.get("/statistics/overview")
def get_statistics_overview(
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return success(Overview(**services.statistics_overview(session, user.id)).model_dump(mode="json"))


@router.get("/statistics/tasks")
def get_task_statistics(
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    data = services.statistics_overview(session, user.id)
    return success({
        key: data[key]
        for key in ("total_tasks", "completed_tasks", "pending_tasks", "task_completion_rate", "task_completions_last_7_days")
    })


@router.get("/statistics/habits")
def get_habit_statistics(
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    data = services.statistics_overview(session, user.id)
    return success({key: data[key] for key in ("total_checkins", "current_streak", "habit_checkins_last_7_days")})
