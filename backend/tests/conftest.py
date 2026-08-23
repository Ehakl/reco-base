import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
import numpy as np

from app.main import app
from app.api.dependencies import get_redis_service, get_embedding_service, get_faiss_service, get_gemini_service, get_recommendation_service
from app.schemas.recommendation import RecommendationResponse, ContextUsed, RecommendationCard

class MockRedisService:
    def __init__(self):
        self.data = {}
        self.history = {}
        self.embeddings = {}

    async def connect(self): pass
    async def disconnect(self): pass

    async def store_context(self, session_id: str, context: dict):
        self.data[f"session:{session_id}:current"] = context

    async def get_context(self, session_id: str) -> dict | None:
        return self.data.get(f"session:{session_id}:current")

    async def append_history(self, session_id: str, context: dict):
        key = f"session:{session_id}:history"
        if key not in self.history:
            self.history[key] = []
        self.history[key].append(context)

    async def get_history(self, session_id: str) -> list[dict]:
        return self.history.get(f"session:{session_id}:history", [])

    async def store_embeddings(self, session_id: str, data: bytes):
        self.embeddings[f"session:{session_id}:embeddings"] = data

    async def get_embeddings(self, session_id: str) -> bytes | None:
        return self.embeddings.get(f"session:{session_id}:embeddings")

    async def is_connected(self) -> bool:
        return True

class MockEmbeddingService:
    def is_loaded(self): return True
    def encode(self, text): return np.zeros(384, dtype=np.float32)
    def encode_batch(self, texts): return np.zeros((len(texts), 384), dtype=np.float32)

class MockFAISSService:
    def create_index(self): return "mock_index"
    def add_vectors(self, index, vectors, metadata): pass
    def search(self, index, query, metadata, k=3): return []
    def serialize_index(self, index, metadata=None): return b"mock_data"
    def deserialize_index(self, data): return "mock_index", []

class MockGeminiService:
    async def generate_recommendations(self, page_context, session_context=None):
        return [
            {
                "title": "Mock Title",
                "description": "Mock Desc",
                "reason": "Mock Reason",
                "confidence": 0.9
            }
        ]
    def _get_fallback_recommendations(self, page_context):
        return [{"title": "Fallback", "description": "Desc", "reason": "Reason", "confidence": 0.5}]

class MockRecommendationService:
    async def get_recommendations(self, session_id):
        if session_id == "unknown":
            return None
        return RecommendationResponse(
            session_id=session_id,
            source="gemini",
            recommendations=[RecommendationCard(title="T", description="D", reason="R", confidence=0.8)],
            context_used=ContextUsed(current_page="http://test.com", session_pages=1, faiss_matches=0)
        )
    
    async def track_page(self, session_id, context):
        return session_id or "new_session", 1

@pytest.fixture
def mock_redis():
    return MockRedisService()

@pytest.fixture
def mock_embedding():
    return MockEmbeddingService()

@pytest.fixture
def mock_faiss():
    return MockFAISSService()

@pytest.fixture
def mock_gemini():
    return MockGeminiService()

@pytest.fixture
def mock_reco():
    return MockRecommendationService()

@pytest_asyncio.fixture
async def client(mock_redis, mock_embedding, mock_faiss, mock_gemini, mock_reco):
    app.dependency_overrides[get_redis_service] = lambda: mock_redis
    app.dependency_overrides[get_embedding_service] = lambda: mock_embedding
    app.dependency_overrides[get_faiss_service] = lambda: mock_faiss
    app.dependency_overrides[get_gemini_service] = lambda: mock_gemini
    app.dependency_overrides[get_recommendation_service] = lambda: mock_reco

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    
    app.dependency_overrides.clear()
