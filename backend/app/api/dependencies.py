from app.config import get_settings
from app.services.redis_service import RedisService
from app.services.embedding_service import EmbeddingService
from app.services.faiss_service import FAISSService
from app.services.gemini_service import GeminiService
from app.services.recommendation_service import RecommendationService

class DependencyRegistry:
    redis_service: RedisService | None = None
    embedding_service: EmbeddingService | None = None
    faiss_service: FAISSService | None = None
    gemini_service: GeminiService | None = None
    recommendation_service: RecommendationService | None = None

registry = DependencyRegistry()

def get_redis_service() -> RedisService:
    return registry.redis_service

def get_embedding_service() -> EmbeddingService:
    return registry.embedding_service

def get_faiss_service() -> FAISSService:
    return registry.faiss_service

def get_gemini_service() -> GeminiService:
    return registry.gemini_service

def get_recommendation_service() -> RecommendationService:
    return registry.recommendation_service
