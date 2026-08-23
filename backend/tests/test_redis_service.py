import pytest
from app.services.redis_service import RedisService
import json
from unittest.mock import AsyncMock, patch

@pytest.fixture
def mock_redis_conn():
    with patch("redis.asyncio.Redis") as mock:
        yield mock.return_value

@pytest.fixture
def redis_service(mock_redis_conn):
    service = RedisService("localhost", 6379, 0, 3600, 50)
    service.redis = mock_redis_conn
    return service

@pytest.mark.asyncio
async def test_store_and_get_context(redis_service, mock_redis_conn):
    mock_redis_conn.get = AsyncMock(return_value=json.dumps({"test": "data"}))
    await redis_service.store_context("123", {"test": "data"})
    mock_redis_conn.set.assert_called_once()
    
    context = await redis_service.get_context("123")
    assert context == {"test": "data"}

@pytest.mark.asyncio
async def test_append_and_get_history(redis_service, mock_redis_conn):
    mock_redis_conn.lrange = AsyncMock(return_value=[json.dumps({"h": 1}), json.dumps({"h": 2})])
    await redis_service.append_history("123", {"h": 3})
    mock_redis_conn.rpush.assert_called_once()
    mock_redis_conn.ltrim.assert_called_once()
    
    history = await redis_service.get_history("123")
    assert len(history) == 2

@pytest.mark.asyncio
async def test_is_connected(redis_service, mock_redis_conn):
    mock_redis_conn.ping = AsyncMock(return_value=True)
    assert await redis_service.is_connected() is True
    
    mock_redis_conn.ping.side_effect = Exception("error")
    assert await redis_service.is_connected() is False
