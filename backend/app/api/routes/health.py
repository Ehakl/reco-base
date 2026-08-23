from fastapi import APIRouter, Depends
from app.schemas.common import HealthResponse
from app.api.dependencies import get_redis_service, get_embedding_service
from app.services.redis_service import RedisService
from app.services.embedding_service import EmbeddingService

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check(
    redis_service: RedisService = Depends(get_redis_service),
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    redis_status = "connected" if await redis_service.is_connected() else "disconnected"
    model_loaded = embedding_service.is_loaded() if embedding_service else False

    return HealthResponse(
        status="ok",
        redis=redis_status,
        model_loaded=model_loaded,
        version="1.0.0"
    )
