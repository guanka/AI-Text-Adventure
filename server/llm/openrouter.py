# server/llm/openrouter.py
import os
from typing import Optional
import httpx

class OpenRouterClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        if not self.api_key or not self.base_url or not self.model:
            raise ValueError("OpenRouterClient initialization failed: api_key, base_url, and model are required.")
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=60.0
        )
    
    async def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 500,
        stream: bool = False
    ) -> dict:
        """发送聊天完成请求"""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "reasoning": {"enabled": False},
            "stream": stream
        }
        
        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload
        )
        print(f"[DEBUG] OpenRouter response status: {response.status_code}")
        print(f"[DEBUG] OpenRouter response body: {response.text}")
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        await self.client.aclose()
