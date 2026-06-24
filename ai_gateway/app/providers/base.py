"""
AI适配网关 - 模型提供商基础接口
定义统一的模型调用接口
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, AsyncIterator
from pydantic import BaseModel


class ChatMessage(BaseModel):
    """对话消息"""
    role: str  # system | user | assistant
    content: str


class ChatRequest(BaseModel):
    """对话请求"""
    messages: List[ChatMessage]
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4096
    stream: bool = False
    extra_params: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """对话响应"""
    content: str
    model: str
    provider: str
    usage: Dict[str, int] = {}  # prompt_tokens, completion_tokens, total_tokens
    finish_reason: str = "stop"
    latency_ms: int = 0


class EmbeddingRequest(BaseModel):
    """向量化请求"""
    texts: List[str]
    model: Optional[str] = None


class EmbeddingResponse(BaseModel):
    """向量化响应"""
    embeddings: List[List[float]]
    model: str
    provider: str
    usage: Dict[str, int] = {}


class BaseProvider(ABC):
    """模型提供商基类"""

    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.is_available = True

    @abstractmethod
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """对话接口"""
        pass

    @abstractmethod
    async def chat_stream(self, request: ChatRequest) -> AsyncIterator[str]:
        """流式对话接口"""
        pass

    @abstractmethod
    async def embedding(self, request: EmbeddingRequest) -> EmbeddingResponse:
        """向量化接口"""
        pass

    @abstractmethod
    async def check_health(self) -> bool:
        """健康检查"""
        pass

    def get_supported_models(self) -> List[str]:
        """获取支持的模型列表"""
        return []

    def validate_request(self, request: ChatRequest) -> bool:
        """验证请求"""
        if not request.messages:
            return False
        return True
