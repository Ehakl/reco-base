import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.recommendation_service import RecommendationService

@pytest.fixture
def reco_service():
    redis = AsyncMock()
    embedding = MagicMock()
    faiss = MagicMock()
    gemini = AsyncMock()
    
    return RecommendationService(redis, embedding, faiss, gemini)

@pytest.mark.asyncio
async def test_cold_start(reco_service):
    reco_service.redis.get_context.return_value = {"title": "Test"}
    reco_service.redis.get_history.return_value = [{"title": "Test"}] # history length 1
    reco_service.gemini.generate_recommendations.return_value = [{"title": "Rec", "description": "D", "reason": "R"}]
    
    res = await reco_service.get_recommendations("sess_1")
    assert res.source == "gemini"
    assert len(res.recommendations) == 1

@pytest.mark.asyncio
async def test_warm_session_hybrid(reco_service):
    reco_service.redis.get_context.return_value = {"title": "Test"}
    reco_service.redis.get_history.return_value = [{"title": "Test1"}, {"title": "Test2"}]
    reco_service.redis.get_embeddings.return_value = b"mock_data"
    
    reco_service.faiss.deserialize_index.return_value = ("idx", [{"title": "Meta"}])
    reco_service.faiss.search.return_value = [{"title": "Similar", "score": 0.9}]
    
    reco_service.gemini.generate_recommendations.return_value = [{"title": "Rec", "description": "D", "reason": "R"}]
    
    res = await reco_service.get_recommendations("sess_1")
    assert res.source == "hybrid"
    assert res.context_used.faiss_matches == 1

@pytest.mark.asyncio
async def test_gemini_failure_fallback(reco_service):
    reco_service.redis.get_context.return_value = {"title": "Test"}
    reco_service.redis.get_history.return_value = [{"title": "Test"}]
    
    reco_service.gemini.generate_recommendations.return_value = []
    reco_service.gemini._get_fallback_recommendations.return_value = [{"title": "Fallback", "description": "D", "reason": "R", "confidence": 0.5}]
    
    res = await reco_service.get_recommendations("sess_1")
    assert res.source == "fallback"
    
@pytest.mark.asyncio
async def test_track_page(reco_service):
    reco_service.redis.get_history.return_value = [{"title": "Test"}]
    reco_service.faiss.deserialize_index.return_value = ("idx", [])
    
    sess, hist = await reco_service.track_page(None, {"title": "Test"})
    assert sess is not None
    assert hist == 1
    reco_service.redis.store_context.assert_called_once()
