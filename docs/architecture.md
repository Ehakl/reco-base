# RecoBase Architecture

This document provides an in-depth view of the RecoBase system architecture, explaining how the components interact to deliver real-time, context-aware recommendations.

## System Overview

RecoBase operates as a distributed system with a client-side extension and a containerized backend. 

```mermaid
graph TD
    subgraph Browser["Client (Chrome Extension)"]
        CS[Content Script]
        UI[React Panel UI]
        BG[Background Worker]
    end

    subgraph Backend["FastAPI Backend (Docker)"]
        API[API Router]
        EXT[Extraction Service]
        EMB[Embedding Engine]
        RAG[Gemini RAG Pipeline]
    end

    subgraph Infrastructure["State & AI"]
        REDIS[(Redis Cache/Session)]
        FAISS[(FAISS Indices)]
        GEMINI((Google Gemini))
    end

    CS -- "Raw DOM / Meta" --> BG
    UI -- "User Interaction" --> BG
    BG -- "POST /track" --> API
    BG -- "GET /recommend" --> API
    
    API --> EXT
    EXT --> EMB
    EXT --> REDIS
    EMB -- "Vectors" --> FAISS
    
    API -- "Retrieve Context" --> FAISS
    FAISS -- "Top K Contexts" --> RAG
    RAG -- "Prompt" --> GEMINI
    GEMINI -- "JSON Specs" --> RAG
    RAG --> API
```

## Component Breakdown

### 1. Presentation Layer (Chrome Extension)
Built with React, Vite, and CRXJS.
*   **Content Script**: Runs in the context of the active webpage. Highly optimized to avoid degrading page load performance. It scans the DOM and passes structured payloads to the Background Worker.
*   **Background Worker**: The central nervous system of the extension. It manages the `session_id`, queues network requests to prevent spamming the backend, and handles cross-origin resource sharing (CORS).
*   **Panel UI**: Rendered inside a Shadow DOM to encapsulate CSS. Provides a skeleton loading state while waiting for the Gemini RAG pipeline.

### 2. Backend Service (FastAPI)
A high-performance asynchronous Python backend.
*   **Pydantic Models**: Ensure strict validation of all incoming extension payloads.
*   **Dependency Injection**: Used for managing Redis connections and ML model singletons, ensuring memory efficiency.

### 3. Session & State (Redis)
Redis serves as the primary fast-storage mechanism.
*   **Session Lifecycles**: Every browser session generates a unique ID. Redis stores a list of visited URLs and their basic text summaries under this ID. Keys have a strict Time-To-Live (TTL) of 24 hours to ensure data privacy and prevent memory leaks.
*   **Rate Limiting**: Protects the expensive Gemini API endpoint from abuse via simple Redis token bucket implementations.

### 4. FAISS Session Memory
Instead of a global product database, RecoBase uses ephemeral vector spaces.
*   When `/track` is called, the backend uses `sentence-transformers/all-MiniLM-L6-v2` to create a 384-dimensional dense vector of the page content.
*   This vector is added to a FAISS `IndexFlatL2` instance specific to the current `session_id`.
*   This design ensures highly personalized semantic retrieval. If a user researches "camping gear," the local FAISS index becomes heavily weighted towards the outdoors.

### 5. Gemini RAG Pipeline
Retrieval-Augmented Generation handles the final intelligent output.
*   When `/recommend` is requested, the backend converts the current page into a vector.
*   It queries the session's FAISS index for the top-k most relevant past page visits.
*   These contexts are formatted into a rigid prompt template instructing Google Gemini to act as a recommendation engine.
*   Gemini processes the cross-domain context (e.g., realizing a user looking at recipes and cast iron skillets wants cooking recommendations) and outputs a structured JSON response.

## Error Handling Strategy

1.  **Extension Isolation**: If extraction fails, the content script fails silently, logging to the console, ensuring the host webpage is never broken.
2.  **Graceful Degradation**: If the Gemini API times out, the backend falls back to returning the raw FAISS nearest-neighbor text summaries as basic recommendations.
3.  **Network Retries**: The Background Worker implements exponential backoff for `/track` requests if the backend is temporarily unreachable.

## Scaling Considerations

While currently a portfolio project, the architecture is designed for scale:
*   **Stateless Backend**: The FastAPI application is stateless. All state lives in Redis and FAISS, allowing horizontally scaled API nodes.
*   **FAISS Optimization**: The current `IndexFlatL2` is exact but slow at massive scale. It can easily be swapped to `IndexIVFFlat` (Inverted File Index) for approximate nearest neighbor search if session histories grow too large.
*   **Model Serving**: The sentence transformer could be extracted to a dedicated GPU-backed inference service (like Triton) rather than running in the FastAPI process.
