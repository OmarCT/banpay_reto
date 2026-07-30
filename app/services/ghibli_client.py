import httpx

from app.core.config import get_settings


class GhibliClient:
    def __init__(self, base_url: str | None = None):
        settings = get_settings()
        self.base_url = base_url or settings.ghibli_api_base_url
        self.client = httpx.AsyncClient(timeout=10.0)

    async def get_resource(self, resource: str) -> list[dict]:
        response = await self.client.get(f"{self.base_url}/{resource}")
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, list):
            return payload
        return [payload]

    async def close(self) -> None:
        await self.client.aclose()
