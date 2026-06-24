"""
AI适配网关 - OpenAI提供商
兼容OpenAI协议的所有模型(GPT-4o, GPT-4等)
"""
import time
from typing import AsyncIterator, Dict, Any
import httpx

from app.providers.base import (
    BaseProvider,
    ChatRequest,
    ChatResponse,
    EmbeddingRequest,
    EmbeddingResponse,
)


class OpenAIProvider(BaseProvider):
    """OpenAI提供商"""

    SUPPORTED_MODELS = [
        "gpt-4o",
        "gpt-4o-mini",
        "gpt-4-turbo",
        "gpt-4",
        "gpt-3.5-turbo",
    ]

    def __init__(self, config: Dict[str, Any]):
        super().__init__("openai", config)
        self.api_key = config.get("api_key", "")
        self.api_endpoint = config.get("api_endpoint", "https://api.openai.com/v1")
        self.default_model = config.get("default_model", "gpt-4o")
        self.timeout = config.get("timeout", 60)

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """调用OpenAI Chat API"""
        start_time = time.time()

        model = request.model or self.default_model
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

        payload = {
            "model": model,
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }

        if request.extra_params:
            payload.update(request.extra_params)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.api_endpoint}/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)
        choice = data["choices"][0]
        usage = data.get("usage", {})

        return ChatResponse(
            content=choice["message"]["content"],
            model=data["model"],
            provider="openai",
            usage={
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
            finish_reason=choice.get("finish_reason", "stop"),
            latency_ms=latency_ms,
        )

    async def chat_stream(self, request: ChatRequest) -> AsyncIterator[str]:
        """流式调用OpenAI Chat API"""
        model = request.model or self.default_model
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

        payload = {
            "model": model,
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.api_endpoint}/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data.strip() == "[DONE]":
                            break
                        import json
                        chunk = json.loads(data)
                        delta = chunk["choices"][0].get("delta", {})
                        if "content" in delta:
                            yield delta["content"]

    async def embedding(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """调用OpenAI Embedding API"""
        model = request.model or "text-embedding-3-small"

        payload = {
            "model": model,
            "input": request.texts,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.api_endpoint}/embeddings",
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()

        embeddings = [item["embedding"] for item in data["data"]]
        usage = data.get("usage", {})

        return EmbeddingResponse(
            embeddings=embeddings,
            model=data["model"],
            provider="openai",
            usage={
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
        )

    async def check_health(self) -> bool:
        """检查OpenAI API可用性"""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.api_endpoint}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
                return response.status_code == 200
        except Exception:
            return False

    def get_supported_models(self) -> list:
        return self.SUPPORTED_MODELS
