import os
import tempfile
import pytest

@pytest.fixture()
def client(monkeypatch):
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setenv("DATABASE_PATH", db_path)
    import importlib, app
    importlib.reload(app)
    app.app.config.update(TESTING=True)
    with app.app.test_client() as client:
        yield client
    try:
        os.unlink(db_path)
    except OSError:
        pass

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"

def test_topics_and_duplicate_validation(client):
    response = client.post("/api/topics", json={"name": "Cloud Computing", "confidence": 2})
    assert response.status_code == 201
    duplicate = client.post("/api/topics", json={"name": "Cloud Computing"})
    assert duplicate.status_code == 409

def test_schedule(client):
    response = client.post("/api/schedule", json={
        "topics": ["Networks", "DBMS"], "days": 3, "weak_topics": ["DBMS"]
    })
    assert response.status_code == 200
    assert len(response.get_json()["plan"]) == 3
    assert response.get_json()["plan"][0]["focus"] == "DBMS"

def test_invalid_schedule(client):
    response = client.post("/api/schedule", json={"topics": ["DBMS"], "days": 99})
    assert response.status_code == 400

def test_quiz_and_analytics(client):
    saved = client.post("/api/quiz-results", json={"topic": "DBMS", "correct": 8, "total": 10})
    assert saved.status_code == 201
    assert saved.get_json()["score"] == 80
    stats = client.get("/api/analytics").get_json()
    assert stats["attempts"] == 1
    assert stats["overall_average"] == 80

def test_invalid_quiz(client):
    response = client.post("/api/quiz-results", json={"topic": "DBMS", "correct": 11, "total": 10})
    assert response.status_code == 400
