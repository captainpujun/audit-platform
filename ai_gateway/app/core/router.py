"""
AI适配网关 - 智能路由
根据模型选择、负载均衡、故障转移策略路由请求到合适的提供商
"""
from typing import Dict, List, Optional
from app.providers.base import BaseProvider, ChatRequest, ChatResponse, EmbeddingRequest, EmbeddingResponse
from app.providers.openai_provider import OpenAIProvider
from app.providers.claude_provider import ClaudeProvider
from app.providers.local_provider import LocalProvider
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ModelRouter:
    """智能模型路由器"""

    def __init__(self):
        self.providers: Dict[str, BaseProvider] = {}
        self.model_provider_map: Dict[str, str] = {}

    async def initialize(self):
        """初始化所有提供商"""
        # 初始化OpenAI
        if settings.OPENAI_API_KEY:
            openai_config = settings.get_provider_config("openai")
            self.providers["openai"] = OpenAIProvider(openai_config.model_dump())
            logger.info("OpenAI提供商已初始化")

        # 初始化Claude
        if settings.CLAUDE_API_KEY:
            claude_config = settings.get_provider_config("claude")
            self.providers["claude"] = ClaudeProvider(claude_config.model_dump())
            logger.info("Claude提供商已初始化")

        # 初始化本地模型
        local_config = settings.get_provider_config("local")
        self.providers["local"] = LocalProvider(local_config.model_dump())
        logger.info("本地模型提供商已初始化")

        # 构建模型-提供商映射
        self._build_model_map()

    def _build_model_map(self):
        """构建模型到提供商的映射"""
        for provider_name, provider in self.providers.items():
            for model in provider.get_supported_models():
                self.model_provider_map[model] = provider_name

    def get_provider_for_model(self, model: str) -> Optional[BaseProvider]:
        """根据模型名获取提供商"""
        # 直接匹配
        if model in self.model_provider_map:
            provider_name = self.model_provider_map[model]
            return self.providers.get(provider_name)

        # 前缀匹配
        if model.startswith("gpt-"):
            return self.providers.get("openai")
        elif model.startswith("claude-"):
            return self.providers.get("claude")
        elif model.startswith(("qwen", "llama", "mistral", "deepseek")):
            return self.providers.get("local")

        # 默认提供商
        return self.providers.get(settings.DEFAULT_PROVIDER)

    async def chat(
        self,
        request: ChatRequest,
        provider_name: Optional[str] = None,
    ) -> ChatResponse:
        """路由对话请求"""
        provider = None

        # 指定提供商
        if provider_name and provider_name in self.providers:
            provider = self.providers[provider_name]
        # 根据模型选择提供商
        elif request.model:
            provider = self.get_provider_for_model(request.model)
        # 使用默认提供商
        else:
            provider = self.providers.get(settings.DEFAULT_PROVIDER)

        if not provider:
            raise ValueError(f"无可用的模型提供商: provider={provider_name}, model={request.model}")

        logger.info(f"路由请求到 {provider.name} provider, model={request.model}")

        try:
            response = await provider.chat(request)
            return response
        except Exception as e:
            logger.error(f"提供商 {provider.name} 调用失败: {e}")
            # 尝试故障转移到其他提供商
            return await self._fallback_chat(request, provider.name)

    async def _fallback_chat(
        self,
        request: ChatRequest,
        failed_provider: str,
    ) -> ChatResponse:
        """故障转移：尝试其他提供商"""
        for name, provider in self.providers.items():
            if name != failed_provider and provider.is_available:
                try:
                    logger.info(f"故障转移到 {name} provider")
                    return await provider.chat(request)
                except Exception as e:
                    logger.error(f"故障转移 {name} 也失败: {e}")
                    continue
        raise Exception("所有提供商均不可用")

    async def chat_stream(
        self,
        request: ChatRequest,
        provider_name: Optional[str] = None,
    ):
        """路由流式对话请求"""
        provider = None

        if provider_name and provider_name in self.providers:
            provider = self.providers[provider_name]
        elif request.model:
            provider = self.get_provider_for_model(request.model)
        else:
            provider = self.providers.get(settings.DEFAULT_PROVIDER)

        if not provider:
            raise ValueError("无可用的模型提供商")

        async for chunk in provider.chat_stream(request):
            yield chunk

    async def embedding(
        self,
        request: EmbeddingRequest,
        provider_name: Optional[str] = None,
    ) -> EmbeddingResponse:
        """路由向量化请求"""
        provider = None

        if provider_name and provider_name in self.providers:
            provider = self.providers[provider_name]
        else:
            # 向量化优先使用OpenAI
            provider = self.providers.get("openai") or self.providers.get("local")

        if not provider:
            raise ValueError("无可用的向量化提供商")

        return await provider.embedding(request)

    def get_available_providers(self) -> List[str]:
        """获取可用提供商列表"""
        return [name for name, p in self.providers.items() if p.is_available]

    def get_all_models(self) -> Dict[str, List[str]]:
        """获取所有可用模型"""
        result = {}
        for name, provider in self.providers.items():
            if provider.is_available:
                result[name] = provider.get_supported_models()
        return result
