def test_users_me(client):
    resp = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert resp.status_code == 200
    assert resp.json() == {"id": 10, "role": "user"}

def test_users_me_no_header(client):
    resp = client.get("/users/me")
    assert resp.status_code == 401

def test_get_user_by_id_self(client):
    resp = client.get("/users/10", headers={"X-User-Id": "10"})
    assert resp.status_code == 200
    assert resp.json()["id"] == 10

def test_get_user_by_id_other_as_regular(client):
    resp = client.get("/users/20", headers={"X-User-Id": "10"})
    assert resp.status_code == 403

def test_get_user_by_id_other_as_admin(client):
    resp = client.get("/users/20", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert resp.status_code == 200
    assert resp.json()["id"] == 20

def test_admin_stats_regular_user(client):
    resp = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert resp.status_code == 403

def test_admin_stats_admin(client):
    client.post("/tasks", json={"title": "Task1", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task2", "status": "done", "priority": 2}, headers={"X-User-Id": "20"})
    resp = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1

def test_regular_user_cannot_delete_foreign_task(client):
    client.post("/tasks", json={"title": "Task", "priority": 3}, headers={"X-User-Id": "10"})
    resp = client.delete("/tasks/1", headers={"X-User-Id": "20"})
    assert resp.status_code == 404

def test_admin_delete_foreign_task(client):
    client.post("/tasks", json={"title": "Task", "priority": 3}, headers={"X-User-Id": "10"})
    resp = client.delete("/admin/tasks/1", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert resp.status_code == 204
    resp = client.get("/tasks/1", headers={"X-User-Id": "10"})
    assert resp.status_code == 404

def test_swagger_tags(client):
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    tags = [tag["name"] for tag in resp.json()["tags"]]
    assert "tasks" in tags
    assert "users" in tags
    assert "admin" in tags