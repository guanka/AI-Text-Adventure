# server/llm/glm.py
import os
from typing import Optional
import httpx


class GLMClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("GLM_API_KEY")
        self.base_url = base_url or os.getenv("GLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=60.0
        )

    async def chat_completion(
        self,
        model: str,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 500,
        stream: bool = False
    ) -> dict:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload
        )
        print(f"[DEBUG] GLM response status: {response.status_code}")
        print(f"[DEBUG] GLM response body: {response.text}")
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
