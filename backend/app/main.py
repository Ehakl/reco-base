from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import get_settings
from app.api.dependencies import registry
from app.services.redis_service import RedisService
from app.services.embedding_service import EmbeddingService
from app.services.faiss_service import FAISSService
from app.services.gemini_service import GeminiService
from app.services.recommendation_service import RecommendationService
from app.api.routes import health, extension

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    
    # Initialize services
    registry.redis_service = RedisService(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        ttl_seconds=settings.REDIS_TTL_SECONDS,
        max_history=settings.MAX_HISTORY_LENGTH
    )
    await registry.redis_service.connect()
    
    registry.embedding_service = EmbeddingService(model_name=settings.EMBEDDING_MODEL)
    registry.embedding_service.load_model()
    
    registry.faiss_service = FAISSService()
    
    registry.gemini_service = GeminiService(
        api_key=settings.GEMINI_API_KEY,
        model_name=settings.GEMINI_MODEL
    )
    
    registry.recommendation_service = RecommendationService(
        redis_service=registry.redis_service,
        embedding_service=registry.embedding_service,
        faiss_service=registry.faiss_service,
        gemini_service=registry.gemini_service
    )
    
    yield
    
    await registry.redis_service.disconnect()

app = FastAPI(
    title="RecoBase Backend",
    description="Backend for RecoBase universal AI recommendation engine.",
    version="1.0.0",
    lifespan=lifespan
)

settings = get_settings()
if settings.BACKEND_CORS_ORIGINS:
    origins = [orig.strip() for orig in settings.BACKEND_CORS_ORIGINS.split(',')]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(health.router)
app.include_router(extension.router)
