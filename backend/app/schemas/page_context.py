from pydantic import BaseModel, HttpUrl, Field
from typing import Literal

class PageContext(BaseModel):
    url: HttpUrl
    title: str = Field(..., max_length=500)
    description: str | None = Field(default=None, max_length=2000)
    price: str | None = Field(default=None, max_length=50)
    currency: str | None = Field(default=None, max_length=10)
    category: str | None = Field(default=None, max_length=200)
    image_url: str | None = None
    locale: str | None = Field(default=None, max_length=20)
    page_type: Literal['product', 'article', 'video', 'unknown'] = 'unknown'
    extracted_via: list[str] = Field(default_factory=list)
    raw_text_snippet: str | None = Field(default=None, max_length=500)

class TrackRequest(BaseModel):
    session_id: str | None = None
    page_context: PageContext
