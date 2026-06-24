"""
智审慧计 - AI分析接口
统一封装AI网关调用，对接 AI Gateway
"""
import json
import uuid
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session, get_ai_session
from app.core.security import get_current_user, require_permissions
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.services.ai_gateway import ai_gateway_service
from app.models.ai_analysis import AITask, AIConversation, AIMessage, AIAnalysisResult, AILog

router = APIRouter()


# ==================== 请求体Schema ====================

class ChatRequest(BaseModel):
    """AI对话请求"""
    message: str
    model: str = "gpt-4o"
    conversation_id: Optional[int] = None
    project_id: Optional[int] = None
    system_prompt: Optional[str] = None


class AnalyzeRequest(BaseModel):
    """AI分析请求"""
    feature_type: str
    context: str
    model: str = "gpt-4o"
    biz_type: Optional[str] = None
    biz_id: Optional[int] = None
    project_id: Optional[int] = None


# ==================== AI模型管理 ====================

@router.get("/models", summary="AI模型列表")
async def list_ai_models(
    current_user: dict = Depends(get_current_user),
):
    """获取可用AI模型列表（从AI网关实时获取）"""
    try:
        gateway_data = await ai_gateway_service.list_models()
        return success_response(data=gateway_data)
    except Exception as e:
        # 网关不可用时返回默认列表
        return success_response(data={
            "providers": ["openai", "claude", "local"],
            "models": {
                "openai": ["gpt-4o", "gpt-4o-mini"],
                "claude": ["claude-3-5-sonnet-20241022"],
                "local": ["qwen2.5:14b"],
            },
            "note": f"AI网关连接失败({str(e)[:50]})，显示默认模型列表",
        })


@router.get("/models/providers", summary="AI提供商状态")
async def list_providers(
    current_user: dict = Depends(get_current_user),
):
    """获取AI提供商状态"""
    try:
        providers = await ai_gateway_service.list_providers()
        return success_response(data=providers)
    except Exception as e:
        return success_response(data={"providers": [], "error": str(e)})


@router.get("/health", summary="AI网关健康检查")
async def ai_health_check(
    current_user: dict = Depends(get_current_user),
):
    """检查AI网关连接状态"""
    result = await ai_gateway_service.health_check()
    return success_response(data=result)


# ==================== AI对话管理 ====================

@router.post("/chat", summary="AI对话")
async def ai_chat(
    data: ChatRequest,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """与AI进行对话（对接AI网关），支持多轮对话并持久化消息"""
    user_id = int(current_user.get("user_id", 0))
    firm_id = current_user.get("firm_id", 1)
    user_id_str = str(user_id)

    try:
        # 如果没有conversation_id，创建新对话
        if not data.conversation_id:
            conv = AIConversation(
                firm_id=firm_id,
                user_id=user_id,
                project_id=data.project_id,
                conversation_title=data.message[:50],
                model_code=data.model,
                message_count=0,
                total_tokens=0,
                status=1,
            )
            db.add(conv)
            await db.flush()
            conversation_id = conv.id
        else:
            conversation_id = data.conversation_id

        # 保存用户消息
        user_msg = AIMessage(
            conversation_id=conversation_id,
            role="user",
            content=data.message,
            model_code=data.model,
        )
        db.add(user_msg)

        # 构建多轮对话消息列表
        history_result = await db.execute(
            select(AIMessage)
            .where(AIMessage.conversation_id == conversation_id)
            .order_by(AIMessage.id.asc())
            .limit(20)
        )
        history = history_result.scalars().all()
        messages = [{"role": m.role, "content": m.content} for m in history]

        if data.system_prompt:
            messages.insert(0, {"role": "system", "content": data.system_prompt})

        # 调用AI网关
        result = await ai_gateway_service.chat(
            messages=messages,
            model=data.model,
            user_id=user_id_str,
        )

        # 提取响应内容
        ai_content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = result.get("usage", {})
        tokens = usage.get("total_tokens", 0)

        # 保存AI回复
        ai_msg = AIMessage(
            conversation_id=conversation_id,
            role="assistant",
            content=ai_content,
            tokens_used=tokens,
            model_code=result.get("model", data.model),
            provider=result.get("model", "").split("/")[0] if "/" in result.get("model", "") else None,
        )
        db.add(ai_msg)

        # 更新对话统计
        conv_result = await db.execute(
            select(AIConversation).where(AIConversation.id == conversation_id)
        )
        conv = conv_result.scalar_one_or_none()
        if conv:
            conv.message_count = (conv.message_count or 0) + 2
            conv.total_tokens = (conv.total_tokens or 0) + tokens

        return success_response(data={
            "conversation_id": conversation_id,
            "message": ai_content,
            "model": result.get("model", data.model),
            "tokens_used": tokens,
        })

    except Exception as e:
        raise AuditException(message=f"AI对话失败: {str(e)}", code=500)


@router.get("/conversations", summary="对话列表")
async def list_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取当前用户的对话列表"""
    user_id = int(current_user.get("user_id", 0))
    firm_id = current_user.get("firm_id", 1)

    query = select(AIConversation).where(
        AIConversation.user_id == user_id,
        AIConversation.firm_id == firm_id,
        AIConversation.status == 1,
    )
    count_query = select(func.count(AIConversation.id)).where(
        AIConversation.user_id == user_id,
        AIConversation.firm_id == firm_id,
        AIConversation.status == 1,
    )

    if project_id:
        query = query.where(AIConversation.project_id == project_id)
        count_query = count_query.where(AIConversation.project_id == project_id)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(AIConversation.id.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    convs = result.scalars().all()

    return page_response(
        data=[_conversation_to_dict(c) for c in convs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/conversations/{conversation_id}/messages", summary="对话消息列表")
async def list_messages(
    conversation_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取指定对话的消息列表"""
    # 验证对话存在且属于当前用户
    conv_result = await db.execute(
        select(AIConversation).where(AIConversation.id == conversation_id)
    )
    conv = conv_result.scalar_one_or_none()
    if not conv:
        raise AuditException(message="对话不存在", code=404)

    user_id = int(current_user.get("user_id", 0))
    if conv.user_id != user_id:
        raise AuditException(message="无权访问此对话", code=403)

    result = await db.execute(
        select(AIMessage)
        .where(AIMessage.conversation_id == conversation_id)
        .order_by(AIMessage.id.asc())
    )
    messages = result.scalars().all()

    return success_response(data=[_message_to_dict(m) for m in messages])


@router.delete("/conversations/{conversation_id}", summary="删除对话")
async def delete_conversation(
    conversation_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """归档（软删除）指定对话"""
    user_id = int(current_user.get("user_id", 0))

    conv_result = await db.execute(
        select(AIConversation).where(AIConversation.id == conversation_id)
    )
    conv = conv_result.scalar_one_or_none()
    if not conv:
        raise AuditException(message="对话不存在", code=404)
    if conv.user_id != user_id:
        raise AuditException(message="无权操作此对话", code=403)

    conv.status = 0
    return success_response(message="对话已删除")


@router.post("/chat/stream", summary="AI流式对话")
async def ai_chat_stream(
    data: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """与AI进行流式对话"""
    user_id = str(current_user.get("user_id", 0))

    try:
        async def generate():
            async for chunk in ai_gateway_service.chat_stream(
                messages=[{"role": "user", "content": data.message}],
                model=data.model,
                user_id=user_id,
            ):
                yield f"data: {chunk}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream")

    except Exception as e:
        raise AuditException(message=f"AI流式对话失败: {str(e)}", code=500)


# ==================== AI统一分析入口 ====================

@router.post("/analyze", summary="AI统一分析入口")
async def ai_analyze(
    data: AnalyzeRequest,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """
    AI统一分析入口 - 供前端AIFeatureSlot组件调用

    feature_type 支持:
    - voucher_scan: 凭证扫描
    - risk_identify: 风险识别
    - sampling: 智能抽样
    - workpaper_gen: 底稿生成
    - compliance_check: 合规检查
    - anomaly_detect: 异常检测
    - confirm_risk: 函证风控
    - wp_review: 底稿复核
    """
    user_id = str(current_user.get("user_id", 0))
    firm_id = current_user.get("firm_id", 1)

    try:
        result = await ai_gateway_service.analyze(
            feature_type=data.feature_type,
            context=data.context,
            model=data.model,
            user_id=user_id,
        )

        ai_content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = result.get("usage", {})

        return success_response(data={
            "feature_type": data.feature_type,
            "biz_type": data.biz_type,
            "biz_id": data.biz_id,
            "model": result.get("model", data.model),
            "analysis": ai_content,
            "tokens_used": usage.get("total_tokens", 0),
            "summary": ai_content[:200] + "..." if len(ai_content) > 200 else ai_content,
        })

    except Exception as e:
        raise AuditException(message=f"AI分析失败: {str(e)}", code=500)


# ==================== AI分析任务管理 ====================

@router.get("/tasks", summary="AI任务列表")
async def list_ai_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    task_type: Optional[str] = None,
    status: Optional[int] = None,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取AI分析任务列表"""
    firm_id = current_user.get("firm_id", 1)

    query = select(AITask).where(AITask.firm_id == firm_id)
    count_query = select(func.count(AITask.id)).where(AITask.firm_id == firm_id)

    if project_id:
        query = query.where(AITask.project_id == project_id)
        count_query = count_query.where(AITask.project_id == project_id)
    if task_type:
        query = query.where(AITask.task_type == task_type)
        count_query = count_query.where(AITask.task_type == task_type)
    if status is not None:
        query = query.where(AITask.task_status == status)
        count_query = count_query.where(AITask.task_status == status)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(AITask.id.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    tasks = result.scalars().all()

    return page_response(
        data=[_task_to_dict(t) for t in tasks],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/tasks/{task_id}", summary="AI任务详情")
async def get_ai_task(
    task_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取AI任务详情"""
    result = await db.execute(select(AITask).where(AITask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise AuditException(message="AI任务不存在", code=404)
    return success_response(data=_task_to_dict(task))


@router.post("/tasks", summary="创建AI任务")
async def create_ai_task(
    project_id: int,
    task_type: str,
    input_params: str = "{}",
    model: str = "gpt-4o",
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(require_permissions(["ai:analysis"])),
):
    """创建AI分析任务"""
    user_id = int(current_user.get("user_id", 0))
    firm_id = current_user.get("firm_id", 1)

    task = AITask(
        firm_id=firm_id,
        project_id=project_id,
        task_type=task_type,
        task_name=f"{task_type}_任务_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        input_params=input_params,
        model_code=model,
        task_status=0,
        created_by=user_id,
    )
    db.add(task)
    await db.flush()

    return success_response(data=_task_to_dict(task), message="AI任务创建成功")


# ==================== AI分析结果管理 ====================

@router.get("/results", summary="AI分析结果列表")
async def list_ai_results(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    business_type: Optional[str] = None,
    analysis_type: Optional[str] = None,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取AI分析结果列表"""
    firm_id = current_user.get("firm_id", 1)

    query = select(AIAnalysisResult).where(AIAnalysisResult.firm_id == firm_id)
    count_query = select(func.count(AIAnalysisResult.id)).where(AIAnalysisResult.firm_id == firm_id)

    if project_id:
        query = query.where(AIAnalysisResult.project_id == project_id)
        count_query = count_query.where(AIAnalysisResult.project_id == project_id)
    if business_type:
        query = query.where(AIAnalysisResult.business_type == business_type)
        count_query = count_query.where(AIAnalysisResult.business_type == business_type)
    if analysis_type:
        query = query.where(AIAnalysisResult.analysis_type == analysis_type)
        count_query = count_query.where(AIAnalysisResult.analysis_type == analysis_type)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(AIAnalysisResult.id.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    items = result.scalars().all()

    return page_response(
        data=[_result_to_dict(r) for r in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/results/{result_id}", summary="AI分析结果详情")
async def get_ai_result(
    result_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取AI分析结果详情"""
    result = await db.execute(select(AIAnalysisResult).where(AIAnalysisResult.id == result_id))
    item = result.scalar_one_or_none()
    if not item:
        raise AuditException(message="AI分析结果不存在", code=404)
    return success_response(data=_result_to_dict(item))


@router.post("/results/{result_id}/accept", summary="采纳AI分析结果")
async def accept_ai_result(
    result_id: int,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """采纳AI分析结果"""
    user_id = int(current_user.get("user_id", 0))
    result = await db.execute(select(AIAnalysisResult).where(AIAnalysisResult.id == result_id))
    item = result.scalar_one_or_none()
    if not item:
        raise AuditException(message="AI分析结果不存在", code=404)

    item.is_accepted = 1
    item.reviewed_by = user_id
    item.reviewed_at = datetime.now().isoformat()

    return success_response(message="AI分析结果已采纳")


@router.post("/results/{result_id}/reject", summary="拒绝AI分析结果")
async def reject_ai_result(
    result_id: int,
    reason: Optional[str] = None,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """拒绝AI分析结果"""
    user_id = int(current_user.get("user_id", 0))
    result = await db.execute(select(AIAnalysisResult).where(AIAnalysisResult.id == result_id))
    item = result.scalar_one_or_none()
    if not item:
        raise AuditException(message="AI分析结果不存在", code=404)

    item.is_accepted = 0
    item.reviewed_by = user_id
    item.reviewed_at = datetime.now().isoformat()
    item.review_comment = reason

    return success_response(message="AI分析结果已拒绝")


# ==================== AI使用统计 ====================

@router.get("/statistics", summary="AI使用统计")
async def get_ai_statistics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(get_current_user),
):
    """获取AI使用统计"""
    firm_id = current_user.get("firm_id", 1)

    # 查询调用统计
    total_query = select(
        func.count(AILog.id),
        func.coalesce(func.sum(AILog.total_tokens), 0),
        func.coalesce(func.sum(AILog.cost), 0.0),
    ).where(AILog.firm_id == firm_id)

    if start_date:
        total_query = total_query.where(AILog.created_at >= start_date)
    if end_date:
        total_query = total_query.where(AILog.created_at <= end_date)

    result = await db.execute(total_query)
    row = result.one()

    # 尝试从网关获取实时统计
    gateway_stats = {}
    try:
        gateway_stats = await ai_gateway_service.get_usage_stats(
            str(current_user.get("user_id", 0))
        )
    except Exception:
        pass

    return success_response(data={
        "total_calls": row[0] or 0,
        "total_tokens": row[1] or 0,
        "total_cost": float(row[2] or 0),
        "gateway_stats": gateway_stats,
    })


@router.get("/logs", summary="AI调用日志")
async def list_ai_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    provider: Optional[str] = None,
    db: AsyncSession = Depends(get_ai_session),
    current_user: dict = Depends(require_permissions(["ai:log"])),
):
    """获取AI调用日志"""
    firm_id = current_user.get("firm_id", 1)

    query = select(AILog).where(AILog.firm_id == firm_id)
    count_query = select(func.count(AILog.id)).where(AILog.firm_id == firm_id)

    if provider:
        query = query.where(AILog.provider == provider)
        count_query = count_query.where(AILog.provider == provider)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(AILog.id.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    logs = result.scalars().all()

    return page_response(
        data=[_log_to_dict(l) for l in logs],
        total=total,
        page=page,
        page_size=page_size,
    )


# ==================== 工具函数 ====================

def _conversation_to_dict(conv: AIConversation) -> dict:
    """AIConversation转字典"""
    return {
        "id": conv.id,
        "firm_id": conv.firm_id,
        "user_id": conv.user_id,
        "project_id": conv.project_id,
        "conversation_title": conv.conversation_title,
        "model_code": conv.model_code,
        "message_count": conv.message_count,
        "total_tokens": conv.total_tokens,
        "status": conv.status,
        "created_at": conv.created_at.isoformat() if conv.created_at else None,
        "updated_at": conv.updated_at.isoformat() if conv.updated_at else None,
    }


def _message_to_dict(msg: AIMessage) -> dict:
    """AIMessage转字典"""
    return {
        "id": msg.id,
        "conversation_id": msg.conversation_id,
        "role": msg.role,
        "content": msg.content,
        "tokens_used": msg.tokens_used,
        "model_code": msg.model_code,
        "provider": msg.provider,
        "latency_ms": msg.latency_ms,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }


def _task_to_dict(task: AITask) -> dict:
    """AITask转字典"""
    return {
        "id": task.id,
        "firm_id": task.firm_id,
        "project_id": task.project_id,
        "task_type": task.task_type,
        "task_name": task.task_name,
        "biz_type": task.biz_type,
        "biz_id": task.biz_id,
        "model_code": task.model_code,
        "provider": task.provider,
        "task_status": task.task_status,
        "result_summary": task.result_summary,
        "error_message": task.error_message,
        "tokens_used": task.tokens_used,
        "latency_ms": task.latency_ms,
        "created_by": task.created_by,
        "started_at": task.started_at,
        "completed_at": task.completed_at,
        "created_at": task.created_at.isoformat() if task.created_at else None,
    }


def _result_to_dict(result: AIAnalysisResult) -> dict:
    """AIAnalysisResult转字典"""
    return {
        "id": result.id,
        "firm_id": result.firm_id,
        "task_id": result.task_id,
        "project_id": result.project_id,
        "business_type": result.business_type,
        "business_id": result.business_id,
        "analysis_type": result.analysis_type,
        "risk_level": result.risk_level,
        "confidence": result.confidence,
        "summary": result.summary,
        "detail": result.detail,
        "suggestions": result.suggestions,
        "model_code": result.model_code,
        "is_accepted": result.is_accepted,
        "reviewed_by": result.reviewed_by,
        "reviewed_at": result.reviewed_at,
        "review_comment": result.review_comment,
        "created_at": result.created_at.isoformat() if result.created_at else None,
    }


def _log_to_dict(log: AILog) -> dict:
    """AILog转字典"""
    return {
        "id": log.id,
        "firm_id": log.firm_id,
        "user_id": log.user_id,
        "request_type": log.request_type,
        "model_code": log.model_code,
        "provider": log.provider,
        "prompt_tokens": log.prompt_tokens,
        "completion_tokens": log.completion_tokens,
        "total_tokens": log.total_tokens,
        "latency_ms": log.latency_ms,
        "status_code": log.status_code,
        "error_message": log.error_message,
        "request_summary": log.request_summary,
        "response_summary": log.response_summary,
        "cost": log.cost,
        "created_at": log.created_at.isoformat() if log.created_at else None,
    }
