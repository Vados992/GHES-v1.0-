import httpx
from ..config import settings

async def get_json(url: str, params: dict | None = None):
    async with httpx.AsyncClient(timeout=settings.request_timeout, follow_redirects=True) as client:
        response = await client.get(url, params=params, headers={"User-Agent": "GHES/1.0 (research metadata; contact: admin@example.org)"})
        response.raise_for_status()
        return response.json()
