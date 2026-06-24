"""
智审慧计 - 审计资料归集模块路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_core_session
from app.core.security import get_current_user
from app.core.response import success_response, page_response
from app.core.exceptions import AuditException
from app.schemas.audit_material import (
    LedgerCreate, LedgerUpdate, LedgerResponse,
    VoucherCreate, VoucherUpdate, VoucherResponse,
    AttachmentCreate, AttachmentResponse,
    SamplingRequest, SamplingResponse,
)
from app.services.audit_material import (
    LedgerService,
    VoucherService,
    SamplingService,
    AttachmentService,
)

router = APIRouter()

# 服务实例
ledger_service = LedgerService()
voucher_service = VoucherService()
sampling_service = SamplingService()
attachment_service = AttachmentService()


# ==================== 企业账套管理 ====================

@router.get("/ledger", summary="账套列表")
async def list_ledgers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取企业账套列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await ledger_service.get_list(
        db, firm_id, project_id=project_id, page=page, page_size=page_size
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/ledger/{ledger_id}", summary="账套详情")
async def get_ledger(
    ledger_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取账套详情"""
    ledger = await ledger_service.get_by_id(db, ledger_id)
    if not ledger:
        raise AuditException(message="账套不存在", code=404)
    return success_response(data=ledger.to_dict())


@router.post("/ledger", summary="创建账套")
async def create_ledger(
    data: LedgerCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建企业账套"""
    firm_id = current_user.get("firm_id", 1)
    ledger = await ledger_service.create(db, firm_id, data)
    return success_response(data=ledger.to_dict(), message="账套创建成功")


@router.put("/ledger/{ledger_id}", summary="更新账套")
async def update_ledger(
    ledger_id: int,
    data: LedgerUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新账套信息"""
    ledger = await ledger_service.update(db, ledger_id, data)
    if not ledger:
        raise AuditException(message="账套不存在", code=404)
    return success_response(data=ledger.to_dict(), message="账套更新成功")


@router.delete("/ledger/{ledger_id}", summary="删除账套")
async def delete_ledger(
    ledger_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """删除账套(软删除)"""
    success = await ledger_service.delete(db, ledger_id)
    if not success:
        raise AuditException(message="账套不存在", code=404)
    return success_response(message="账套删除成功")


@router.post("/ledger/import", summary="导入账套")
async def import_ledger(
    project_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """导入企业账套数据"""
    # TODO: 实现文件解析和数据导入逻辑
    return success_response(message="账套导入功能开发中")


# ==================== 记账凭证管理 ====================

@router.get("/voucher", summary="凭证列表")
async def list_vouchers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    account_set_id: Optional[int] = None,
    period: Optional[str] = None,
    is_audited: Optional[bool] = None,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取记账凭证列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await voucher_service.get_list(
        db, firm_id, project_id=project_id, ledger_id=account_set_id,
        page=page, page_size=page_size
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.get("/voucher/{voucher_id}", summary="凭证详情")
async def get_voucher(
    voucher_id: int,
    is_ai_analysis: bool = Query(False, description="是否启用AI分析"),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取凭证详情(含凭证明细)"""
    voucher = await voucher_service.get_by_id(db, voucher_id)
    if not voucher:
        raise AuditException(message="凭证不存在", code=404)
    return success_response(data=voucher.to_dict())


@router.post("/voucher", summary="创建凭证")
async def create_voucher(
    data: VoucherCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建记账凭证"""
    firm_id = current_user.get("firm_id", 1)
    voucher = await voucher_service.create(db, firm_id, data)
    return success_response(data=voucher.to_dict(), message="凭证创建成功")


@router.put("/voucher/{voucher_id}", summary="更新凭证")
async def update_voucher(
    voucher_id: int,
    data: VoucherUpdate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """更新凭证"""
    voucher = await voucher_service.update(db, voucher_id, data)
    if not voucher:
        raise AuditException(message="凭证不存在", code=404)
    return success_response(data=voucher.to_dict(), message="凭证更新成功")


@router.delete("/voucher/{voucher_id}", summary="删除凭证")
async def delete_voucher(
    voucher_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """删除凭证(软删除)"""
    success = await voucher_service.delete(db, voucher_id)
    if not success:
        raise AuditException(message="凭证不存在", code=404)
    return success_response(message="凭证删除成功")


@router.get("/voucher/summary", summary="凭证汇总")
async def get_voucher_summary(
    project_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取凭证汇总信息"""
    firm_id = current_user.get("firm_id", 1)
    summary = await voucher_service.get_summary(db, firm_id, project_id)
    return success_response(data=summary)


@router.post("/voucher/import", summary="批量导入凭证")
async def import_vouchers(
    project_id: int,
    account_set_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """批量导入记账凭证"""
    # TODO: 实现文件解析和批量导入逻辑
    return success_response(message="凭证批量导入功能开发中")


@router.post("/voucher/{voucher_id}/ai-analyze", summary="AI凭证分析")
async def ai_analyze_voucher(
    voucher_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI分析单张凭证"""
    # TODO: 调用AI网关进行凭证分析
    return success_response(data={"ai_result": "AI凭证分析结果"})


# ==================== 智能抽样 ====================

@router.post("/voucher/smart-sample", summary="AI智能抽凭")
async def smart_sample_voucher(
    data: SamplingRequest,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """AI智能抽凭"""
    firm_id = current_user.get("firm_id", 1)
    result = await sampling_service.execute_sampling(db, firm_id, data)
    return success_response(data=result)


# ==================== 审计附件管理 ====================

@router.get("/attachment", summary="附件列表")
async def list_attachments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    project_id: Optional[int] = None,
    category: Optional[int] = None,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """获取审计附件列表"""
    firm_id = current_user.get("firm_id", 1)
    items, total = await attachment_service.get_list(
        db, firm_id, project_id=project_id, page=page, page_size=page_size
    )
    return page_response(data=[item.to_dict() for item in items], total=total, page=page, page_size=page_size)


@router.post("/attachment", summary="创建附件记录")
async def create_attachment(
    data: AttachmentCreate,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """创建审计附件记录"""
    firm_id = current_user.get("firm_id", 1)
    user_id = int(current_user.get("user_id", 0))
    attachment = await attachment_service.create(db, firm_id, user_id, data)
    return success_response(data=attachment.to_dict(), message="附件创建成功")


@router.delete("/attachment/{attachment_id}", summary="删除附件")
async def delete_attachment(
    attachment_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """删除审计附件"""
    success = await attachment_service.delete(db, attachment_id)
    if not success:
        raise AuditException(message="附件不存在", code=404)
    return success_response(message="附件删除成功")


@router.post("/attachment/{attachment_id}/ocr", summary="OCR识别")
async def ocr_recognize(
    attachment_id: int,
    db: AsyncSession = Depends(get_core_session),
    current_user: dict = Depends(get_current_user),
):
    """调用AI进行OCR识别"""
    # TODO: 调用AI网关进行OCR识别
    attachment = await attachment_service.update_ocr_result(
        db, attachment_id, "pending", "OCR识别任务已提交"
    )
    return success_response(data=attachment.to_dict(), message="OCR识别任务已提交")
