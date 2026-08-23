import pytest

@pytest.mark.asyncio
async def test_track_new_session(client):
    payload = {
        "page_context": {
            "url": "https://example.com",
            "title": "Example Page"
        }
    }
    response = await client.post("/api/v1/extension/track", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "new_session"
    assert data["status"] == "success"
    assert data["history_length"] == 1

@pytest.mark.asyncio
async def test_track_existing_session(client):
    payload = {
        "session_id": "existing123",
        "page_context": {
            "url": "https://example.com/2",
            "title": "Example Page 2"
        }
    }
    response = await client.post("/api/v1/extension/track", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "existing123"

@pytest.mark.asyncio
async def test_track_invalid_input(client):
    payload = {
        "page_context": {
            # missing url and title
        }
    }
    response = await client.post("/api/v1/extension/track", json=payload)
    assert response.status_code == 422
