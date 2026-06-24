"""
智审慧计 - AI网关客户端服务
封装对 AI Gateway 的 HTTP 调用
"""
from typing import Optional, Dict, Any, AsyncIterator
import httpx

from app.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class AIGatewayService:
    """AI网关客户端"""

    def __init__(self):
        self.base_url = settings.AI_GATEWAY_URL
        self.api_key = settings.AI_GATEWAY_API_KEY
        self.timeout = 120

    def _headers(self, user_id: Optional[str] = None) -> Dict[str, str]:
        """构建请求头"""
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        if user_id:
            headers["X-User-Id"] = user_id
        return headers

    async def health_check(self) -> Dict[str, Any]:
        """检查AI网关健康状态"""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(f"{self.base_url}/health")
                resp.raise_for_status()
                return resp.json()
        except Exception as e:
            logger.error(f"AI网关健康检查失败: {e}")
            return {"status": "unhealthy", "error": str(e)}

    async def list_models(self) -> Dict[str, Any]:
        """获取可用模型列表"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.get(
                f"{self.base_url}/api/v1/models/list",
                headers=self._headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def list_providers(self) -> Dict[str, Any]:
        """获取提供商列表"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.get(
                f"{self.base_url}/api/v1/models/providers",
                headers=self._headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def chat(
        self,
        messages: list,
        model: str = "gpt-4o",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        conversation_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        对话补全

        Args:
            messages: [{"role": "user", "content": "..."}]
            model: 模型编码
            temperature: 温度
            max_tokens: 最大token数
            conversation_id: 对话ID（可选，用于多轮对话）
            user_id: 用户ID
        """
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if conversation_id:
            payload["conversation_id"] = conversation_id

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post(
                f"{self.base_url}/api/v1/chat/completions",
                json=payload,
                headers=self._headers(user_id),
            )
            resp.raise_for_status()
            return resp.json()

    async def chat_stream(
        self,
        messages: list,
        model: str = "gpt-4o",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        user_id: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """流式对话"""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/v1/chat/completions",
                json=payload,
                headers=self._headers(user_id),
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data.strip() == "[DONE]":
                            break
                        yield data

    async def create_conversation(
        self,
        system_prompt: Optional[str] = None,
        max_window: int = 10,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """创建对话上下文"""
        params = {"max_window": max_window}
        if system_prompt:
            params["system_prompt"] = system_prompt

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post(
                f"{self.base_url}/api/v1/chat/conversations",
                params=params,
                headers=self._headers(user_id),
            )
            resp.raise_for_status()
            return resp.json()

    async def delete_conversation(self, conversation_id: str) -> bool:
        """删除对话"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.delete(
                f"{self.base_url}/api/v1/chat/conversations/{conversation_id}",
                headers=self._headers(),
            )
            return resp.status_code == 200

    async def get_usage_stats(self, user_id: Optional[str] = None) -> Dict[str, Any]:
        """获取使用统计"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.get(
                f"{self.base_url}/api/v1/models/usage",
                headers=self._headers(user_id),
            )
            resp.raise_for_status()
            return resp.json()

    async def analyze(
        self,
        feature_type: str,
        context: str,
        model: str = "gpt-4o",
        system_prompt: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        AI统一分析（封装chat调用，构建审计专用prompt）

        Args:
            feature_type: 功能类型 (voucher_scan/risk_identify/sampling/workpaper_gen/compliance_check/anomaly_detect/confirm_risk/wp_review)
            context: 分析上下文（如凭证数据、底稿内容等）
            model: 模型编码
            system_prompt: 自定义系统提示词
            user_id: 用户ID
        """
        # 审计专用系统提示词
        audit_prompts = {
            "voucher_scan": "你是一个专业的审计助手，负责扫描和分析会计凭证。请识别凭证中的异常、错误或风险点。",
            "risk_identify": "你是一个专业的审计风险评估专家。请根据提供的信息识别和评估审计风险。",
            "sampling": "你是一个审计抽样专家。请根据风险评估结果推荐最优抽样方案。",
            "workpaper_gen": "你是一个审计底稿编制专家。请根据审计程序和发现生成规范的审计底稿内容。",
            "compliance_check": "你是一个审计合规检查专家。请检查审计工作是否符合适用的审计准则和法规要求。",
            "anomaly_detect": "你是一个财务异常检测专家。请分析财务数据，识别可能的异常、舞弊或错误。",
            "confirm_risk": "你是一个函证风险控制专家。请评估函证过程中的风险并提供控制建议。",
            "wp_review": "你是一个审计底稿复核专家。请复核底稿的完整性、准确性和合规性。",
        }

        sys_prompt = system_prompt or audit_prompts.get(
            feature_type,
            "你是一个专业的审计助手。请根据提供的信息进行分析并给出专业建议。"
        )

        messages = [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": context},
        ]

        return await self.chat(
            messages=messages,
            model=model,
            temperature=0.3,  # 审计分析用较低温度以保持一致性
            max_tokens=8192,
            user_id=user_id,
        )


# 全局单例
ai_gateway_service = AIGatewayService()
