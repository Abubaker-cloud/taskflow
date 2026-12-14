
import pytest

from app import create_app, db


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
    })

    # Create database tables before running tests
    with app.app_context():
        db.create_all()

    with app.test_client() as client:
        yield client

    # Clean up after tests
    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "healthy"
    assert data["application"] == "TaskFlow"


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200


def test_create_task(client):
    response = client.post("/api/tasks", json={
        "title": "Learn Kubernetes",
        "description": "Deploy TaskFlow on Kubernetes"
    })

    assert response.status_code == 201
    assert response.get_json()["title"] == "Learn Kubernetes"


def test_get_all_tasks(client):
    client.post("/api/tasks", json={
        "title": "Test Task"
    })

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_get_single_task(client):
    create_response = client.post("/api/tasks", json={
        "title": "Test Task"
    })

    task_id = create_response.get_json()["id"]

    response = client.get(f"/api/tasks/{task_id}")

    assert response.status_code == 200
    assert response.get_json()["title"] == "Test Task"


def test_update_task(client):
    create_response = client.post("/api/tasks", json={
        "title": "Old Title"
    })

    task_id = create_response.get_json()["id"]

    response = client.put(f"/api/tasks/{task_id}", json={
        "title": "New Title",
        "completed": True
    })

    assert response.status_code == 200
    assert response.get_json()["title"] == "New Title"
    assert response.get_json()["completed"] is True


def test_delete_task(client):
    create_response = client.post("/api/tasks", json={
        "title": "Task to Delete"
    })

    task_id = create_response.get_json()["id"]

    response = client.delete(f"/api/tasks/{task_id}")

    assert response.status_code == 200

    get_response = client.get(f"/api/tasks/{task_id}")

    assert get_response.status_code == 404


def test_create_task_without_title(client):
    response = client.post("/api/tasks", json={
        "description": "Missing title"
    })

    assert response.status_code == 400


def test_create_task_with_priority(client):
    response = client.post("/api/tasks", json={
        "title": "Deploy TaskFlow",
        "priority": "high"
    })

    assert response.status_code == 201

    data = response.get_json()
    assert data["priority"] == "high"


def test_create_task_default_priority(client):
    response = client.post("/api/tasks", json={
        "title": "Default Priority Task"
    })

    assert response.status_code == 201
    assert response.get_json()["priority"] == "medium"


def test_create_task_invalid_priority(client):
    response = client.post("/api/tasks", json={
        "title": "Invalid Task",
        "priority": "urgent"
    })

    assert response.status_code == 400


def test_update_task_priority(client):
    create_response = client.post("/api/tasks", json={
        "title": "Update Priority Task",
        "priority": "high"
    })

    task_id = create_response.get_json()["id"]

    response = client.put(f"/api/tasks/{task_id}", json={
        "priority": "low"
    })

    assert response.status_code == 200
    assert response.get_json()["priority"] == "low"


def test_update_task_invalid_priority(client):
    create_response = client.post("/api/tasks", json={
        "title": "Invalid Update Task"
    })

    task_id = create_response.get_json()["id"]

    response = client.put(f"/api/tasks/{task_id}", json={
        "priority": "urgent"
    })

    assert response.status_code == 400
