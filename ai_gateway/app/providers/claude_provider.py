"""
AI适配网关 - Claude提供商
兼容Anthropic Claude协议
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


class ClaudeProvider(BaseProvider):
    """Claude提供商"""

    SUPPORTED_MODELS = [
        "claude-3-5-sonnet-20241022",
        "claude-3-opus-20240229",
        "claude-3-sonnet-20240229",
        "claude-3-haiku-20240307",
    ]

    def __init__(self, config: Dict[str, Any]):
        super().__init__("claude", config)
        self.api_key = config.get("api_key", "")
        self.api_endpoint = config.get("api_endpoint", "https://api.anthropic.com/v1")
        self.default_model = config.get("default_model", "claude-3-5-sonnet-20241022")
        self.timeout = config.get("timeout", 60)

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """调用Claude Messages API"""
        start_time = time.time()

        model = request.model or self.default_model

        # Claude需要将system消息单独提取
        system_prompt = ""
        messages = []
        for msg in request.messages:
            if msg.role == "system":
                system_prompt = msg.content
            else:
                messages.append({"role": msg.role, "content": msg.content})

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
        }

        if system_prompt:
            payload["system"] = system_prompt

        if request.extra_params:
            payload.update(request.extra_params)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.api_endpoint}/messages",
                json=payload,
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)
        content = data["content"][0]["text"] if data["content"] else ""
        usage = data.get("usage", {})

        return ChatResponse(
            content=content,
            model=data["model"],
            provider="claude",
            usage={
                "prompt_tokens": usage.get("input_tokens", 0),
                "completion_tokens": usage.get("output_tokens", 0),
                "total_tokens": usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
            },
            finish_reason=data.get("stop_reason", "end_turn"),
            latency_ms=latency_ms,
        )

    async def chat_stream(self, request: ChatRequest) -> AsyncIterator[str]:
        """流式调用Claude Messages API"""
        model = request.model or self.default_model

        system_prompt = ""
        messages = []
        for msg in request.messages:
            if msg.role == "system":
                system_prompt = msg.content
            else:
                messages.append({"role": msg.role, "content": msg.content})

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": True,
        }

        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.api_endpoint}/messages",
                json=payload,
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        import json
                        data = json.loads(line[6:])
                        if data["type"] == "content_block_delta":
                            yield data["delta"]["text"]

    async def embedding(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """Claude暂不支持原生Embedding，抛出异常"""
        raise NotImplementedError("Claude does not support embeddings API")

    async def check_health(self) -> bool:
        """检查Claude API可用性"""
        try:
            # 发送一个简单的测试请求
            test_request = ChatRequest(
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=10,
            )
            await self.chat(test_request)
            return True
        except Exception:
            return False

    def get_supported_models(self) -> list:
        return self.SUPPORTED_MODELS
