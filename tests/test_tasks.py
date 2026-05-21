def test_create_task_success(client):
    response = client.post("/tasks", json={
        "title": "Test task",
        "description": "Test desc",
        "status": "todo",
        "priority": 3
    }, headers={"X-User-Id": "10"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Test task"
    assert data["owner_id"] == 10

def test_create_task_title_too_short(client):
    response = client.post("/tasks", json={
        "title": "ab",
        "priority": 3
    }, headers={"X-User-Id": "10"})
    assert response.status_code == 422

def test_create_task_no_user_id(client):
    response = client.post("/tasks", json={
        "title": "Task",
        "priority": 3
    })
    assert response.status_code == 401

def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json={"title": "Task10", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task20", "priority": 3}, headers={"X-User-Id": "20"})
    resp = client.get("/tasks", headers={"X-User-Id": "10"})
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task10"

def test_filter_tasks_by_status_and_priority(client):
    client.post("/tasks", json={"title": "Task1", "status": "todo", "priority": 2}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task2", "status": "in_progress", "priority": 4}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task3", "status": "todo", "priority": 5}, headers={"X-User-Id": "10"})
    resp = client.get("/tasks?status=todo&min_priority=3", headers={"X-User-Id": "10"})
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task3"

def test_update_task_status(client):
    client.post("/tasks", json={"title": "Task", "priority": 3}, headers={"X-User-Id": "10"})
    resp = client.patch("/tasks/1/status", json={"status": "done"}, headers={"X-User-Id": "10"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"

def test_get_task_not_found_or_foreign(client):
    client.post("/tasks", json={"title": "Task", "priority": 3}, headers={"X-User-Id": "10"})
    resp = client.get("/tasks/1", headers={"X-User-Id": "20"})
    assert resp.status_code == 404
    resp = client.get("/tasks/999", headers={"X-User-Id": "10"})
    assert resp.status_code == 404

def test_delete_task(client):
    client.post("/tasks", json={"title": "Task", "priority": 3}, headers={"X-User-Id": "10"})
    resp = client.delete("/tasks/1", headers={"X-User-Id": "10"})
    assert resp.status_code == 204
    resp = client.get("/tasks/1", headers={"X-User-Id": "10"})
    assert resp.status_code == 404

def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}