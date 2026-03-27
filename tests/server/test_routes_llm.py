import pytest
from fastapi.testclient import TestClient
from server.api.routes import app

client = TestClient(app)

def test_init_llm():
    response = client.post("/api/llm/init", json={
        "api_key": "test-key"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_start_game_llm():
    from server.api.routes import app
    from fastapi.testclient import TestClient
    test_client = TestClient(app)
    
    response = test_client.post("/api/game/start", json={
        "username": "test",
        "job": "warrior"
    })
    assert response.status_code == 200
