"""
AI适配网关 - 本地私有化模型提供商
兼容Ollama、vLLM、LocalAI等本地部署方案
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


class LocalProvider(BaseProvider):
    """本地私有化模型提供商"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("local", config)
        self.api_endpoint = config.get("api_endpoint", "http://localhost:11434")
        self.default_model = config.get("default_model", "qwen2.5:14b")
        self.timeout = config.get("timeout", 120)

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """调用本地模型(兼容Ollama API)"""
        start_time = time.time()

        model = request.model or self.default_model
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
            },
        }

        if request.extra_params:
            payload["options"].update(request.extra_params)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.api_endpoint}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        return ChatResponse(
            content=data["message"]["content"],
            model=data.get("model", model),
            provider="local",
            usage={
                "prompt_tokens": data.get("prompt_eval_count", 0),
                "completion_tokens": data.get("eval_count", 0),
                "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0),
            },
            finish_reason="stop" if data.get("done") else "length",
            latency_ms=latency_ms,
        )

    async def chat_stream(self, request: ChatRequest) -> AsyncIterator[str]:
        """流式调用本地模型"""
        model = request.model or self.default_model
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
            },
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.api_endpoint}/api/chat",
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.strip():
                        import json
                        data = json.loads(line)
                        if "message" in data and "content" in data["message"]:
                            yield data["message"]["content"]
                        if data.get("done"):
                            break

    async def embedding(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """调用本地模型Embedding(兼容Ollama API)"""
        model = request.model or self.default_model

        embeddings = []
        for text in request.texts:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_endpoint}/api/embeddings",
                    json={"model": model, "prompt": text},
                )
                response.raise_for_status()
                data = response.json()
                embeddings.append(data["embedding"])

        return EmbeddingResponse(
            embeddings=embeddings,
            model=model,
            provider="local",
            usage={"total_tokens": 0},
        )

    async def check_health(self) -> bool:
        """检查本地模型可用性"""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.api_endpoint}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

    def get_supported_models(self) -> list:
        """获取本地可用模型列表(需要运行时查询)"""
        return ["qwen2.5:14b", "llama3:8b", "mistral:7b", "deepseek-coder:14b"]
