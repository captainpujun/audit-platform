"""
AI适配网关 - 对话上下文管理
管理多轮对话的上下文窗口和历史记录
"""
import time
from typing import Dict, List, Optional
from collections import defaultdict

from app.providers.base import ChatMessage
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ConversationContext:
    """对话上下文"""

    def __init__(
        self,
        conversation_id: str,
        system_prompt: Optional[str] = None,
        max_window: int = 10,
    ):
        self.conversation_id = conversation_id
        self.system_prompt = system_prompt
        self.max_window = max_window
        self.messages: List[ChatMessage] = []
        self.created_at = time.time()
        self.last_active = time.time()
        self.total_tokens = 0

    def add_message(self, role: str, content: str):
        """添加消息"""
        self.messages.append(ChatMessage(role=role, content=content))
        self.last_active = time.time()

        # 保持窗口大小
        if len(self.messages) > self.max_window * 2:
            # 保留最近的对话轮次
            self.messages = self.messages[-(self.max_window * 2):]

    def get_messages(self, include_system: bool = True) -> List[ChatMessage]:
        """获取消息列表"""
        result = []
        if include_system and self.system_prompt:
            result.append(ChatMessage(role="system", content=self.system_prompt))
        result.extend(self.messages)
        return result

    def clear(self):
        """清空上下文"""
        self.messages.clear()
        self.total_tokens = 0


class ContextManager:
    """对话上下文管理器"""

    def __init__(self):
        self.contexts: Dict[str, ConversationContext] = {}
        self.user_conversations: Dict[str, List[str]] = defaultdict(list)

    def create_conversation(
        self,
        conversation_id: str,
        user_id: str,
        system_prompt: Optional[str] = None,
        max_window: Optional[int] = None,
    ) -> ConversationContext:
        """创建新对话"""
        context = ConversationContext(
            conversation_id=conversation_id,
            system_prompt=system_prompt,
            max_window=max_window or settings.DEFAULT_CONTEXT_WINDOW,
        )
        self.contexts[conversation_id] = context
        self.user_conversations[user_id].append(conversation_id)

        logger.info(f"创建对话: {conversation_id}, 用户: {user_id}")
        return context

    def get_conversation(self, conversation_id: str) -> Optional[ConversationContext]:
        """获取对话上下文"""
        return self.contexts.get(conversation_id)

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ):
        """向对话添加消息"""
        context = self.contexts.get(conversation_id)
        if context:
            context.add_message(role, content)

    def get_messages(
        self,
        conversation_id: str,
        include_system: bool = True,
    ) -> List[ChatMessage]:
        """获取对话消息"""
        context = self.contexts.get(conversation_id)
        if context:
            return context.get_messages(include_system)
        return []

    def get_user_conversations(self, user_id: str) -> List[Dict]:
        """获取用户的所有对话"""
        result = []
        for conv_id in self.user_conversations.get(user_id, []):
            context = self.contexts.get(conv_id)
            if context:
                result.append({
                    "conversation_id": conv_id,
                    "message_count": len(context.messages),
                    "created_at": context.created_at,
                    "last_active": context.last_active,
                })
        return result

    def delete_conversation(self, conversation_id: str) -> bool:
        """删除对话"""
        if conversation_id in self.contexts:
            del self.contexts[conversation_id]
            # 清理用户对话列表
            for user_id, conv_ids in self.user_conversations.items():
                if conversation_id in conv_ids:
                    conv_ids.remove(conversation_id)
            logger.info(f"删除对话: {conversation_id}")
            return True
        return False

    def clear_conversation(self, conversation_id: str) -> bool:
        """清空对话内容"""
        context = self.contexts.get(conversation_id)
        if context:
            context.clear()
            return True
        return False

    async def cleanup(self):
        """清理过期对话"""
        now = time.time()
        expire_seconds = settings.CONTEXT_EXPIRE_HOURS * 3600

        expired_ids = []
        for conv_id, context in self.contexts.items():
            if now - context.last_active > expire_seconds:
                expired_ids.append(conv_id)

        for conv_id in expired_ids:
            self.delete_conversation(conv_id)

        if expired_ids:
            logger.info(f"清理了 {len(expired_ids)} 个过期对话")

    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            "total_conversations": len(self.contexts),
            "total_messages": sum(len(c.messages) for c in self.contexts.values()),
            "total_users": len(self.user_conversations),
        }
