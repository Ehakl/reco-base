import uuid
import json
from app.schemas.recommendation import RecommendationResponse, ContextUsed, RecommendationCard

class RecommendationService:
    def __init__(self, redis_service, embedding_service, faiss_service, gemini_service):
        self.redis = redis_service
        self.embedding = embedding_service
        self.faiss = faiss_service
        self.gemini = gemini_service

    async def get_recommendations(self, session_id: str) -> RecommendationResponse | None:
        context = await self.redis.get_context(session_id)
        if not context:
            return None
        
        history = await self.redis.get_history(session_id)
        source = 'gemini'
        similar_pages = None
        faiss_matches = 0

        if len(history) >= 2:
            index_data = await self.redis.get_embeddings(session_id)
            if index_data:
                index, metadata = self.faiss.deserialize_index(index_data)
                
                # Query index with current page
                current_text = f"{context.get('title', '')} {context.get('description', '')}"
                query_vec = self.embedding.encode(current_text)
                
                similar_pages = self.faiss.search(index, query_vec, metadata, k=3)
                faiss_matches = len(similar_pages)
                source = 'hybrid'

        recs_data = await self.gemini.generate_recommendations(context, similar_pages)
        
        if not recs_data:
            if similar_pages:
                recs_data = [{
                    "title": p.get('title', 'Similar Page'),
                    "description": p.get('description', ''),
                    "reason": "Found via FAISS similarity search",
                    "confidence": p.get('score', 0.5),
                    "url": p.get('url')
                } for p in similar_pages]
                source = 'faiss'
            else:
                recs_data = self.gemini._get_fallback_recommendations(context)
                source = 'fallback'
                
        cards = [RecommendationCard(**r) for r in recs_data]

        return RecommendationResponse(
            session_id=session_id,
            source=source,
            recommendations=cards,
            context_used=ContextUsed(
                current_page=context.get('url', ''),
                session_pages=len(history),
                faiss_matches=faiss_matches
            )
        )

    async def track_page(self, session_id: str | None, page_context: dict) -> tuple[str, int]:
        if not session_id:
            session_id = str(uuid.uuid4())
            
        await self.redis.store_context(session_id, page_context)
        await self.redis.append_history(session_id, page_context)
        
        history = await self.redis.get_history(session_id)
        
        text = f"{page_context.get('title', '')} {page_context.get('description', '')}"
        vec = self.embedding.encode(text)
        
        index_data = await self.redis.get_embeddings(session_id)
        index, metadata = self.faiss.deserialize_index(index_data)
        
        self.faiss.add_vectors(index, vec, metadata)
        metadata.append(page_context)
        
        new_index_data = self.faiss.serialize_index(index, metadata)
        await self.redis.store_embeddings(session_id, new_index_data)
        
        return session_id, len(history)
