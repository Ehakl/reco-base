import re
from urllib.parse import urlparse

def sanitize_text(text: str | None, max_length: int = 500) -> str | None:
    if text is None:
        return None
    # Strip HTML tags
    text = re.sub(r'<[^>]*>', '', text)
    # Trim whitespace
    text = text.strip()
    # Truncate
    return text[:max_length]

def sanitize_url(url: str | None) -> str | None:
    if url is None:
        return None
    try:
        result = urlparse(url)
        if all([result.scheme, result.netloc]):
            return url
    except Exception:
        pass
    return None
