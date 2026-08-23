from fastapi import APIRouter, Depends, HTTPException
from app.schemas.page_context import TrackRequest
from app.schemas.recommendation import RecommendationResponse
from app.schemas.common import TrackResponse
from app.api.dependencies import get_recommendation_service
from app.services.recommendation_service import RecommendationService
from app.utils.sanitize import sanitize_text, sanitize_url

router = APIRouter(prefix="/api/v1/extension", tags=["extension"])

@router.post("/track", response_model=TrackResponse)
async def track_page(
    request: TrackRequest,
    recommendation_service: RecommendationService = Depends(get_recommendation_service)
):
    # Sanitize inputs
    pc = request.page_context
    sanitized_context = {
        "url": str(pc.url) if pc.url else None,
        "title": sanitize_text(pc.title),
        "description": sanitize_text(pc.description),
        "price": sanitize_text(pc.price),
        "currency": sanitize_text(pc.currency),
        "category": sanitize_text(pc.category),
        "image_url": sanitize_url(pc.image_url),
        "locale": sanitize_text(pc.locale),
        "page_type": pc.page_type,
        "raw_text_snippet": sanitize_text(pc.raw_text_snippet)
    }

    session_id, history_length = await recommendation_service.track_page(request.session_id, sanitized_context)

    return TrackResponse(
        session_id=session_id,
        status="success",
        history_length=history_length
    )

@router.get("/recommend", response_model=RecommendationResponse)
async def get_recommendations(
    session_id: str,
    recommendation_service: RecommendationService = Depends(get_recommendation_service)
):
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
        
    try:
        response = await recommendation_service.get_recommendations(session_id)
        if not response:
            raise HTTPException(status_code=404, detail="Session not found")
        return response
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Recommendation service failed: {e}")
