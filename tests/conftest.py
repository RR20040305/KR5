import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage

@pytest.fixture
def client():
    storage.tasks.clear()
    storage.next_id = 1
    return TestClient(app)