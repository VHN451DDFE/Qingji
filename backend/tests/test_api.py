from app.core.config import settings


def data(response):
    assert response.status_code < 400, response.text
    body = response.json()
    assert body["code"] == 0
    return body["data"]


def test_requires_authentication(client):
    response = client.get("/api/v1/tasks")
    assert response.status_code == 401


def test_task_lifecycle_and_user_isolation(client, auth_headers, other_headers):
    created = data(client.post("/api/v1/tasks", headers=auth_headers, json={"title": "读书"}))
    task_id = created["id"]
    assert data(client.post(f"/api/v1/tasks/{task_id}/complete", headers=auth_headers))["status"] == "completed"
    assert data(client.post(f"/api/v1/tasks/{task_id}/reopen", headers=auth_headers))["status"] == "pending"
    assert data(client.patch(f"/api/v1/tasks/{task_id}", headers=auth_headers, json={"title": "复习"}))["title"] == "复习"

    stranger = client.get(f"/api/v1/tasks/{task_id}", headers=other_headers)
    assert stranger.status_code == 404
    assert client.delete(f"/api/v1/tasks/{task_id}", headers=other_headers).status_code == 404
    assert data(client.delete(f"/api/v1/tasks/{task_id}", headers=auth_headers))["deleted"]


def test_tasks_can_be_filtered_by_shanghai_due_date(client, auth_headers):
    data(client.post("/api/v1/tasks", headers=auth_headers, json={"title": "今天截止", "due_date": "2030-05-12T23:59:59+08:00"}))
    data(client.post("/api/v1/tasks", headers=auth_headers, json={"title": "明天截止", "due_date": "2030-05-13T23:59:59+08:00"}))
    tasks = data(client.get("/api/v1/tasks?due_date=2030-05-12", headers=auth_headers))
    assert [task["title"] for task in tasks] == ["今天截止"]


def test_habit_checkin_is_idempotent_and_records_are_scoped(client, auth_headers):
    habit = data(client.post("/api/v1/habits", headers=auth_headers, json={"name": "散步"}))
    url = f"/api/v1/habits/{habit['id']}/check-in"
    first = data(client.post(url, headers=auth_headers))
    second = data(client.post(url, headers=auth_headers))
    assert first["id"] == second["id"]
    assert data(client.get("/api/v1/habits", headers=auth_headers))[0]["checked_in_today"]
    assert data(client.delete(url, headers=auth_headers))["cancelled"]
    assert not data(client.get("/api/v1/habits", headers=auth_headers))[0]["checked_in_today"]
    assert data(client.delete(f"/api/v1/habits/{habit['id']}", headers=auth_headers))["deleted"]
    assert data(client.get("/api/v1/habits", headers=auth_headers)) == []


def test_habit_isolation(client, auth_headers, other_headers):
    habit = data(client.post("/api/v1/habits", headers=auth_headers, json={"name": "散步"}))
    assert client.get(f"/api/v1/habits/{habit['id']}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/habits/{habit['id']}", headers=other_headers).status_code == 404


def test_habit_update_and_account_deletion(client, auth_headers):
    habit = data(client.post("/api/v1/habits", headers=auth_headers, json={"name": "旧名称"}))
    updated = data(client.patch(f"/api/v1/habits/{habit['id']}", headers=auth_headers, json={"name": "新名称"}))
    assert updated["name"] == "新名称"
    note = data(client.post("/api/v1/notes", headers=auth_headers, json={"title": "待注销数据"}))
    user_result = client.delete("/api/v1/users/me", headers=auth_headers)
    assert data(user_result)["deleted"]
    assert client.get(f"/api/v1/notes/{note['id']}", headers=auth_headers).status_code == 401


def test_notes_search_update_and_soft_delete(client, auth_headers):
    note = data(client.post("/api/v1/notes", headers=auth_headers, json={"title": "课程", "content": "微积分复习"}))
    assert len(data(client.get("/api/v1/notes?search=微积分", headers=auth_headers))) == 1
    updated = data(client.patch(f"/api/v1/notes/{note['id']}", headers=auth_headers, json={"title": "数学"}))
    assert updated["title"] == "数学"
    assert client.post("/api/v1/notes", headers=auth_headers, json={"title": "  "}).status_code == 422
    assert client.post("/api/v1/notes", headers=auth_headers, json={"title": "x", "content": "a" * 10001}).status_code == 422
    assert client.patch(f"/api/v1/notes/{note['id']}", headers=auth_headers, json={"content": None}).status_code == 422
    assert data(client.delete(f"/api/v1/notes/{note['id']}", headers=auth_headers))["deleted"]
    assert data(client.get("/api/v1/notes", headers=auth_headers)) == []


def test_note_isolation(client, auth_headers, other_headers):
    note = data(client.post("/api/v1/notes", headers=auth_headers, json={"title": "仅自己可见"}))
    assert client.get(f"/api/v1/notes/{note['id']}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/v1/notes/{note['id']}", headers=other_headers).status_code == 404


def test_login_fails_closed_without_wechat_credentials(client):
    response = client.post("/api/v1/auth/wechat-login", json={"code": "temporary-code"})
    assert response.status_code == 503


def test_wechat_login_issues_session(client, monkeypatch):
    import app.services as services

    async def fake_exchange(_code):
        return "mock-openid"

    monkeypatch.setattr(services, "exchange_wechat_code", fake_exchange)
    response = client.post("/api/v1/auth/wechat-login", json={"code": "temporary-code"})
    session_data = data(response)
    assert session_data["access_token"]
    assert session_data["user"]["id"] > 0
    assert client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {session_data['access_token']}"}).status_code == 200


def test_statistics_return_real_empty_values(client, auth_headers):
    overview = data(client.get("/api/v1/statistics/overview", headers=auth_headers))
    assert overview["total_tasks"] == 0
    assert overview["task_completion_rate"] == 0
    assert len(overview["task_completions_last_7_days"]) == 7
