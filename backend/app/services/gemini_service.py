import google.generativeai as genai
from google.api_core import exceptions as genai_exceptions
import json
import re
import logging

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str, model_name: str):
        self.model_name = model_name
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(self.model_name)

    async def generate_recommendations(self, page_context: dict, session_context: list[dict] | None = None) -> list[dict]:
        prompt = self._build_prompt(page_context, session_context)
        try:
            response = await self.model.generate_content_async(prompt)
            return self._parse_response(response.text)
        except genai_exceptions.GoogleAPIError as e:
            logger.error(f"Gemini API error: {e}")
            return self._get_fallback_recommendations(page_context)
        except Exception as e:
            logger.error(f"Unexpected error calling Gemini: {e}")
            return self._get_fallback_recommendations(page_context)

    def _build_prompt(self, page_context: dict, session_context: list[dict] | None) -> str:
        prompt = f"Given the user is looking at this page context:\n{json.dumps(page_context)}\n"
        if session_context:
            prompt += f"And they previously looked at these similar pages:\n{json.dumps(session_context)}\n"
        prompt += """
        Please generate 3 recommendations for this user.
        Return the result as a JSON array of objects, with each object having the following fields:
        - title: string
        - description: string
        - reason: string
        - price: string or null
        - image_url: string or null
        - url: string or null
        - confidence: float between 0.0 and 1.0
        Do not wrap in markdown or backticks, just valid JSON array.
        """
        return prompt

    def _parse_response(self, text: str) -> list[dict]:
        try:
            data = json.loads(text)
            if isinstance(data, list):
                return self._validate_and_fix(data)
        except json.JSONDecodeError:
            pass

        # Try stripping markdown
        stripped = re.sub(r'```json\n(.*?)\n```', r'\1', text, flags=re.DOTALL)
        try:
            data = json.loads(stripped)
            if isinstance(data, list):
                return self._validate_and_fix(data)
        except json.JSONDecodeError:
            pass

        # Regex extract array
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
                if isinstance(data, list):
                    return self._validate_and_fix(data)
            except json.JSONDecodeError:
                pass

        return []

    def _validate_and_fix(self, recs: list[dict]) -> list[dict]:
        valid_recs = []
        for rec in recs:
            if 'title' in rec and 'description' in rec and 'reason' in rec:
                rec.setdefault('confidence', 0.8)
                valid_recs.append(rec)
        return valid_recs

    def _get_fallback_recommendations(self, page_context: dict) -> list[dict]:
        return [
            {
                "title": f"More like {page_context.get('title', 'this')}",
                "description": "Explore more content in this category.",
                "reason": "Fallback recommendation based on current view",
                "confidence": 0.5
            },
            {
                "title": "Popular in this Category",
                "description": "See what others are viewing.",
                "reason": "Generic popular suggestion",
                "confidence": 0.5
            },
            {
                "title": "You might also like",
                "description": "Discover similar items.",
                "reason": "Generic similar suggestion",
                "confidence": 0.5
            }
        ]
