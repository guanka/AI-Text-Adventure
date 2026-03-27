import pytest
from fastapi.testclient import TestClient
from server.api.routes import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Game API" in response.json()["message"]

def test_start_game():
    response = client.post("/api/game/start", json={
        "username": "test",
        "job": "warrior"
    })
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "story" in data
    assert "status" in data
    assert len(data["choices"]) > 0

def test_start_game_mage():
    response = client.post("/api/game/start", json={
        "username": "mage_player",
        "job": "mage"
    })
    assert response.status_code == 200
    data = response.json()
    assert "法师" in data["story"] or "mage" in data["story"].lower()

def test_make_choice():
    start_response = client.post("/api/game/start", json={
        "username": "test",
        "job": "mage"
    })
    session_id = start_response.json()["session_id"]
    
    response = client.post("/api/game/choice", json={
        "session_id": session_id,
        "choice_index": 0
    })
    assert response.status_code == 200
    data = response.json()
    assert "story" in data
    assert "choices" in data

def test_invalid_session():
    response = client.post("/api/game/choice", json={
        "session_id": "invalid",
        "choice_index": 0
    })
    assert response.status_code == 404

def test_command_look():
    start_response = client.post("/api/game/start", json={
        "username": "test",
        "job": "priest"
    })
    session_id = start_response.json()["session_id"]
    
    response = client.post("/api/game/command", json={
        "session_id": session_id,
        "command": "look"
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["story"]) > 0

def test_get_status():
    start_response = client.post("/api/game/start", json={
        "username": "test",
        "job": "warrior"
    })
    session_id = start_response.json()["session_id"]
    
    response = client.get(f"/api/game/status/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id
