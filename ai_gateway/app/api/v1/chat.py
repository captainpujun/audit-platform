"""
AI适配网关 - 对话接口
统一的Chat API，兼容OpenAI格式
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Header, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.providers.base import ChatMessage, ChatRequest
from app.deps import model_router, rate_limiter, key_manager, context_manager

router = APIRouter()


class ChatCompletionMessage(BaseModel):
    """消息格式(兼容OpenAI)"""
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    """对话请求(兼容OpenAI格式)"""
    model: str = "gpt-4o"
    messages: List[ChatCompletionMessage]
    temperature: float = 0.7
    max_tokens: int = 4096
    stream: bool = False
    conversation_id: Optional[str] = None


class ChatCompletionChoice(BaseModel):
    """对话响应选项"""
    index: int = 0
    message: ChatCompletionMessage
    finish_reason: str = "stop"


class ChatCompletionUsage(BaseModel):
    """Token使用量"""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    """对话响应(兼容OpenAI格式)"""
    id: str
    object: str = "chat.completion"
    model: str
    choices: List[ChatCompletionChoice]
    usage: ChatCompletionUsage


@router.post("/completions", summary="对话补全")
async def chat_completions(
    request: ChatCompletionRequest,
    authorization: Optional[str] = Header(None),
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    """
    对话补全接口(兼容OpenAI格式)
    支持流式和非流式响应
    """
    user_id = x_user_id or "anonymous"

    # 检查限流
    rate_check = rate_limiter.check_rate_limit(user_id, request.model)
    if not rate_check["allowed"]:
        raise HTTPException(
            status_code=429,
            detail={
                "error": {
                    "message": rate_check["reason"],
                    "type": "rate_limit_error",
                    "retry_after": rate_check["retry_after"],
                }
            },
        )

    # 构建内部请求
    chat_request = ChatRequest(
        messages=[ChatMessage(role=m.role, content=m.content) for m in request.messages],
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
        stream=request.stream,
    )

    # 处理对话上下文
    if request.conversation_id:
        context = context_manager.get_conversation(request.conversation_id)
        if context:
            # 将历史消息合并
            history = context.get_messages()
            chat_request.messages = history + chat_request.messages

    # 记录请求
    rate_limiter.record_request(user_id, request.model)

    # 流式响应
    if request.stream:
        async def generate():
            async for chunk in model_router.chat_stream(chat_request):
                yield f"data: {chunk}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream")

    # 非流式响应
    try:
        response = await model_router.chat(chat_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": {"message": str(e)}})

    # 记录上下文
    if request.conversation_id:
        context_manager.add_message(request.conversation_id, "user", request.messages[-1].content)
        context_manager.add_message(request.conversation_id, "assistant", response.content)

    # 记录使用量
    key_manager.record_usage(
        response.provider,
        response.usage.get("total_tokens", 0),
    )

    # 构建响应
    import uuid
    return ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4().hex[:8]}",
        model=response.model,
        choices=[
            ChatCompletionChoice(
                message=ChatCompletionMessage(role="assistant", content=response.content),
                finish_reason=response.finish_reason,
            )
        ],
        usage=ChatCompletionUsage(**response.usage),
    )


@router.post("/conversations", summary="创建对话")
async def create_conversation(
    system_prompt: Optional[str] = None,
    max_window: int = 10,
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    """创建新对话上下文"""
    import uuid
    user_id = x_user_id or "anonymous"
    conversation_id = str(uuid.uuid4())

    context = context_manager.create_conversation(
        conversation_id=conversation_id,
        user_id=user_id,
        system_prompt=system_prompt,
        max_window=max_window,
    )

    return {
        "conversation_id": conversation_id,
        "system_prompt": system_prompt,
        "max_window": max_window,
    }


@router.get("/conversations/{conversation_id}", summary="获取对话信息")
async def get_conversation(conversation_id: str):
    """获取对话上下文信息"""
    context = context_manager.get_conversation(conversation_id)
    if not context:
        raise HTTPException(status_code=404, detail="对话不存在")

    return {
        "conversation_id": context.conversation_id,
        "message_count": len(context.messages),
        "created_at": context.created_at,
        "last_active": context.last_active,
    }


@router.delete("/conversations/{conversation_id}", summary="删除对话")
async def delete_conversation(conversation_id: str):
    """删除对话上下文"""
    if context_manager.delete_conversation(conversation_id):
        return {"status": "deleted"}
    raise HTTPException(status_code=404, detail="对话不存在")
