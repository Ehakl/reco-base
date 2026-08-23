from pydantic import BaseModel, Field
from typing import Literal

class RecommendationCard(BaseModel):
    title: str
    description: str
    price: str | None = None
    image_url: str | None = None
    reason: str
    url: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)

class ContextUsed(BaseModel):
    current_page: str
    session_pages: int
    faiss_matches: int

class RecommendationResponse(BaseModel):
    session_id: str
    source: Literal['faiss', 'gemini', 'hybrid', 'fallback']
    recommendations: list[RecommendationCard]
    context_used: ContextUsed
