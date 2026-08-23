import pytest

@pytest.mark.asyncio
async def test_recommend_valid_session(client):
    response = await client.get("/api/v1/extension/recommend?session_id=test_session")
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "test_session"
    assert data["source"] == "gemini"
    assert len(data["recommendations"]) == 1
    assert data["context_used"]["current_page"] == "http://test.com"

@pytest.mark.asyncio
async def test_recommend_unknown_session(client):
    response = await client.get("/api/v1/extension/recommend?session_id=unknown")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_recommend_missing_session_id(client):
    response = await client.get("/api/v1/extension/recommend")
    assert response.status_code == 422
