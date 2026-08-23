# RecoBase API Documentation

This document details the RESTful API endpoints exposed by the RecoBase FastAPI backend.

## Base URL
All endpoints are relative to the backend server URL. When running locally via Docker Compose, the base URL is:
`http://localhost:8000`

## Authentication
**Version 1 (v1) currently requires no authentication.** 
The API is designed to be used locally by the Chrome Extension. Session tracking is managed implicitly via browser-generated Session IDs.

---

## Endpoints

### 1. Health Check
Check the status of the API, Redis connection, and ML model initialization.

* **Method:** `GET`
* **Path:** `/health`
* **Description:** Returns the operational status of core backend services.

**Response Schema:**
```json
{
  "status": "string",
  "redis_connected": "boolean",
  "model_loaded": "boolean",
  "version": "string"
}
```

**Example Request:**
```bash
curl -X GET http://localhost:8000/health
```

**Example Response:**
```json
{
  "status": "healthy",
  "redis_connected": true,
  "model_loaded": true,
  "version": "1.0.0"
}
```

---

### 2. Track Page Context
Send extracted DOM metadata to the backend to update the session's semantic memory.

* **Method:** `POST`
* **Path:** `/api/v1/extension/track`
* **Description:** Ingests page context, generates vector embeddings, and stores them in the session FAISS index and Redis.

**Request Schema (`TrackRequest`):**
```json
{
  "session_id": "string",
  "url": "string (url)",
  "title": "string",
  "description": "string (optional)",
  "content_type": "string (optional, e.g., 'product', 'article')",
  "metadata": "object (optional)"
}
```

**Response Schema:**
```json
{
  "status": "string",
  "message": "string"
}
```

**Example Request:**
```bash
curl -X POST http://localhost:8000/api/v1/extension/track \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "ext_sess_98765",
    "url": "https://example.com/product/123",
    "title": "Sony WH-1000XM5 Headphones",
    "description": "Industry leading noise canceling headphones.",
    "content_type": "product",
    "metadata": {"price": "398.00", "currency": "USD"}
  }'
```

**Example Response:**
```json
{
  "status": "success",
  "message": "Context tracked and embeddings generated."
}
```

---

### 3. Get Recommendations
Fetch intelligent recommendations based on the accumulated session context.

* **Method:** `GET`
* **Path:** `/api/v1/extension/recommend`
* **Description:** Performs FAISS retrieval on the session history and leverages Gemini RAG to return synthesized recommendations.

**Query Parameters:**
* `session_id` (string, required): The unique identifier for the current browsing session.
* `limit` (integer, optional, default=5): Maximum number of recommendations to return.

**Response Schema (`RecommendResponse`):**
```json
{
  "session_id": "string",
  "recommendations": [
    {
      "title": "string",
      "description": "string",
      "reasoning": "string",
      "suggested_query": "string (optional)"
    }
  ],
  "context_used": "integer"
}
```

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/extension/recommend?session_id=ext_sess_98765&limit=3"
```

**Example Response:**
```json
{
  "session_id": "ext_sess_98765",
  "recommendations": [
    {
      "title": "Premium Headphone Stands",
      "description": "A stylish stand to protect and display your Sony headphones.",
      "reasoning": "You recently viewed high-end over-ear headphones.",
      "suggested_query": "wooden headphone stands"
    },
    {
      "title": "High-Res Audio Streaming Services",
      "description": "Tidal or Qobuz subscriptions for lossless audio.",
      "reasoning": "To maximize the quality of the WH-1000XM5.",
      "suggested_query": "lossless audio streaming comparison"
    }
  ],
  "context_used": 4
}
```

## Error Responses

The API uses standard HTTP status codes and detailed JSON error messages.

**400 Bad Request**
Validation error in request payload.
```json
{
  "detail": [
    {
      "loc": ["body", "url"],
      "msg": "invalid or missing URL scheme",
      "type": "value_error.url.scheme"
    }
  ]
}
```

**429 Too Many Requests**
Rate limit exceeded (e.g., calling `/recommend` too frequently).
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds."
}
```

**500 Internal Server Error**
Model inference failure or Gemini API issues.
```json
{
  "detail": "Failed to generate recommendations: Upstream AI provider timeout."
}
```
