"""
智审慧计 - AI分析相关 ORM模型（audit_ai 库）
"""
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class AITask(BaseModel):
    """AI分析任务"""
    __tablename__ = "ai_task"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    project_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="关联项目ID")
    task_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="任务类型: voucher_scan/risk_identify/sampling/workpaper_gen/compliance_check/anomaly_detect/confirm_risk/wp_review")
    task_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="任务名称")
    biz_type: Mapped[Optional[str]] = mapped_column(String(50), comment="业务类型")
    biz_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="业务记录ID")
    input_params: Mapped[Optional[str]] = mapped_column(Text, comment="输入参数JSON")
    model_code: Mapped[Optional[str]] = mapped_column(String(50), comment="使用的模型编码")
    provider: Mapped[Optional[str]] = mapped_column(String(50), comment="模型提供商")
    task_status: Mapped[int] = mapped_column(Integer, default=0, comment="任务状态: 0-待执行 1-执行中 2-已完成 3-失败 4-已取消")
    result_summary: Mapped[Optional[str]] = mapped_column(Text, comment="结果摘要")
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="错误信息")
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, comment="消耗Token数")
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, comment="耗时(毫秒)")
    created_by: Mapped[Optional[int]] = mapped_column(BigInteger, comment="创建人ID")
    started_at: Mapped[Optional[str]] = mapped_column(String(30), comment="开始执行时间")
    completed_at: Mapped[Optional[str]] = mapped_column(String(30), comment="完成时间")

    # 关系
    results: Mapped[List["AIAnalysisResult"]] = relationship(back_populates="task")


class AIConversation(BaseModel):
    """AI对话"""
    __tablename__ = "ai_conversation"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="用户ID")
    project_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="关联项目ID")
    conversation_title: Mapped[Optional[str]] = mapped_column(String(200), comment="对话标题")
    model_code: Mapped[Optional[str]] = mapped_column(String(50), comment="使用的模型编码")
    system_prompt: Mapped[Optional[str]] = mapped_column(Text, comment="系统提示词")
    message_count: Mapped[int] = mapped_column(Integer, default=0, comment="消息数量")
    total_tokens: Mapped[int] = mapped_column(Integer, default=0, comment="累计Token数")
    status: Mapped[int] = mapped_column(Integer, default=1, comment="状态: 1-活跃 0-已归档")

    # 关系
    messages: Mapped[List["AIMessage"]] = relationship(back_populates="conversation")


class AIMessage(BaseModel):
    """AI对话消息"""
    __tablename__ = "ai_message"

    conversation_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("ai_conversation.id"), nullable=False, comment="对话ID")
    role: Mapped[str] = mapped_column(String(20), nullable=False, comment="角色: system/user/assistant")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="消息内容")
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, comment="消息Token数")
    model_code: Mapped[Optional[str]] = mapped_column(String(50), comment="使用的模型")
    provider: Mapped[Optional[str]] = mapped_column(String(50), comment="提供商")
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, comment="响应耗时")

    # 关系
    conversation: Mapped["AIConversation"] = relationship(back_populates="messages")


class AIAnalysisResult(BaseModel):
    """AI分析结果"""
    __tablename__ = "ai_analysis_result"

    firm_id: Mapped[int] = mapped_column(BigInteger, nullable=False, comment="事务所ID")
    task_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("ai_task.id"), comment="关联任务ID")
    project_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="关联项目ID")
    business_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="业务类型: voucher/workpaper/risk/misstatement/confirmation")
    business_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="业务记录ID")
    analysis_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="分析类型: risk_scan/anomaly_detect/compliance_check/content_generate/suggestion")
    risk_level: Mapped[Optional[str]] = mapped_column(String(20), comment="风险等级: low/medium/high/critical")
    confidence: Mapped[Optional[float]] = mapped_column(Float, comment="置信度 0-1")
    summary: Mapped[Optional[str]] = mapped_column(Text, comment="分析摘要")
    detail: Mapped[Optional[str]] = mapped_column(Text, comment="详细结果JSON")
    suggestions: Mapped[Optional[str]] = mapped_column(Text, comment="建议JSON")
    model_code: Mapped[Optional[str]] = mapped_column(String(50), comment="使用的模型")
    is_accepted: Mapped[Optional[int]] = mapped_column(Integer, comment="是否被采纳: null-待审核 1-采纳 0-拒绝")
    reviewed_by: Mapped[Optional[int]] = mapped_column(BigInteger, comment="审核人ID")
    reviewed_at: Mapped[Optional[str]] = mapped_column(String(30), comment="审核时间")
    review_comment: Mapped[Optional[str]] = mapped_column(Text, comment="审核意见")

    # 关系
    task: Mapped[Optional["AITask"]] = relationship(back_populates="results")


class AILog(BaseModel):
    """AI调用日志"""
    __tablename__ = "ai_log"

    firm_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="事务所ID")
    user_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="用户ID")
    request_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="请求类型: chat/analyze/embedding")
    model_code: Mapped[str] = mapped_column(String(50), nullable=False, comment="模型编码")
    provider: Mapped[str] = mapped_column(String(50), nullable=False, comment="提供商")
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0, comment="输入Token数")
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0, comment="输出Token数")
    total_tokens: Mapped[int] = mapped_column(Integer, default=0, comment="总Token数")
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, comment="响应耗时(毫秒)")
    status_code: Mapped[int] = mapped_column(Integer, default=200, comment="HTTP状态码")
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="错误信息")
    request_summary: Mapped[Optional[str]] = mapped_column(String(500), comment="请求摘要")
    response_summary: Mapped[Optional[str]] = mapped_column(String(500), comment="响应摘要")
    cost: Mapped[float] = mapped_column(Float, default=0.0, comment="估算费用(美元)")
