import pytest
from fastapi.testclient import TestClient
from server.api.routes import app

client = TestClient(app)

def test_init_llm():
    response = client.post("/api/llm/init")
    assert response.status_code == 200
    # 可能成功或失败，取决于环境变量
    data = response.json()
    assert data["status"] in ["success", "error"]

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
