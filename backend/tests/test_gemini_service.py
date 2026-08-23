import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from app.services.gemini_service import GeminiService
from google.api_core import exceptions as genai_exceptions

@pytest.fixture
def gemini_service():
    with patch("app.services.gemini_service.genai.configure"):
        with patch("app.services.gemini_service.genai.GenerativeModel"):
            service = GeminiService("fake_key", "fake_model")
            return service

def test_parse_valid_json(gemini_service):
    js = '[{"title": "T1", "description": "D1", "reason": "R1"}]'
    res = gemini_service._parse_response(js)
    assert len(res) == 1
    assert res[0]["title"] == "T1"
    assert res[0]["confidence"] == 0.8

def test_parse_markdown_json(gemini_service):
    js = '```json\n[{"title": "T1", "description": "D1", "reason": "R1"}]\n```'
    res = gemini_service._parse_response(js)
    assert len(res) == 1

def test_parse_malformed(gemini_service):
    js = 'invalid json'
    res = gemini_service._parse_response(js)
    assert len(res) == 0

@pytest.mark.asyncio
async def test_api_error_fallback(gemini_service):
    gemini_service.model.generate_content_async = AsyncMock(side_effect=genai_exceptions.GoogleAPIError("API Error"))
    res = await gemini_service.generate_recommendations({"title": "Test Page"})
    assert len(res) == 3
    assert res[0]["title"] == "More like Test Page"
