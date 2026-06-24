"""
智审慧计 - 审计资料 Service层
包含智能抽样、资料导入等核心业务逻辑
"""
import random
import math
from typing import Optional, List
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_material import Ledger, Voucher, Attachment
from app.schemas.audit_material import (
    LedgerCreate, LedgerUpdate,
    VoucherCreate, VoucherUpdate,
    AttachmentCreate,
    SamplingRequest, SamplingResponse
)


class LedgerService:
    """账簿服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        project_id: Optional[int] = None,
        keyword: Optional[str] = None
    ) -> tuple[List[Ledger], int]:
        stmt = select(Ledger).where(Ledger.firm_id == firm_id, Ledger.status == 1)
        if project_id:
            stmt = stmt.where(Ledger.project_id == project_id)
        if keyword:
            stmt = stmt.where(Ledger.ledger_name.contains(keyword))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(Ledger.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, ledger_id: int) -> Optional[Ledger]:
        stmt = select(Ledger).where(Ledger.id == ledger_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: LedgerCreate, imported_by: int) -> Ledger:
        ledger = Ledger(
            firm_id=firm_id,
            imported_by=imported_by,
            imported_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            **data.model_dump()
        )
        db.add(ledger)
        await db.flush()
        await db.refresh(ledger)
        return ledger

    async def update(self, db: AsyncSession, ledger_id: int, data: LedgerUpdate) -> Optional[Ledger]:
        ledger = await self.get_by_id(db, ledger_id)
        if not ledger:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(ledger, field, value)
        await db.flush()
        await db.refresh(ledger)
        return ledger

    async def delete(self, db: AsyncSession, ledger_id: int) -> bool:
        ledger = await self.get_by_id(db, ledger_id)
        if not ledger:
            return False
        ledger.status = 0
        await db.flush()
        return True

    async def update_import_status(self, db: AsyncSession, ledger_id: int, status: str, voucher_count: int = 0, total_amount: float = 0):
        """更新导入状态"""
        ledger = await self.get_by_id(db, ledger_id)
        if ledger:
            ledger.import_status = status
            ledger.voucher_count = voucher_count
            ledger.total_amount = total_amount
            await db.flush()


class VoucherService:
    """凭证服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        ledger_id: Optional[int] = None,
        project_id: Optional[int] = None,
        keyword: Optional[str] = None,
        is_sampled: Optional[int] = None
    ) -> tuple[List[Voucher], int]:
        stmt = select(Voucher).where(Voucher.firm_id == firm_id, Voucher.status == 1)
        if ledger_id:
            stmt = stmt.where(Voucher.ledger_id == ledger_id)
        if project_id:
            stmt = stmt.where(Voucher.project_id == project_id)
        if keyword:
            stmt = stmt.where(
                (Voucher.voucher_no.contains(keyword)) |
                (Voucher.summary.contains(keyword))
            )
        if is_sampled is not None:
            stmt = stmt.where(Voucher.is_sampled == is_sampled)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(Voucher.voucher_date, Voucher.voucher_no).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def get_by_id(self, db: AsyncSession, voucher_id: int) -> Optional[Voucher]:
        stmt = select(Voucher).where(Voucher.id == voucher_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, firm_id: int, data: VoucherCreate) -> Voucher:
        voucher = Voucher(firm_id=firm_id, **data.model_dump())
        db.add(voucher)
        await db.flush()
        await db.refresh(voucher)
        return voucher

    async def update(self, db: AsyncSession, voucher_id: int, data: VoucherUpdate) -> Optional[Voucher]:
        voucher = await self.get_by_id(db, voucher_id)
        if not voucher:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(voucher, field, value)
        await db.flush()
        await db.refresh(voucher)
        return voucher

    async def delete(self, db: AsyncSession, voucher_id: int) -> bool:
        voucher = await self.get_by_id(db, voucher_id)
        if not voucher:
            return False
        voucher.status = 0
        await db.flush()
        return True

    async def get_summary(self, db: AsyncSession, ledger_id: int) -> dict:
        """获取凭证汇总"""
        stmt = select(
            func.count(Voucher.id).label("count"),
            func.sum(Voucher.debit_amount).label("total_debit"),
            func.sum(Voucher.credit_amount).label("total_credit")
        ).where(Voucher.ledger_id == ledger_id, Voucher.status == 1)
        result = await db.execute(stmt)
        row = result.one()
        return {
            "count": row.count or 0,
            "total_debit": float(row.total_debit or 0),
            "total_credit": float(row.total_credit or 0)
        }


class SamplingService:
    """智能抽样服务"""

    async def execute_sampling(self, db: AsyncSession, firm_id: int, request: SamplingRequest) -> SamplingResponse:
        """执行智能抽样"""
        # 1. 获取符合条件的凭证
        stmt = select(Voucher).where(
            Voucher.firm_id == firm_id,
            Voucher.ledger_id == request.ledger_id,
            Voucher.status == 1
        )

        if request.min_amount is not None:
            stmt = stmt.where(Voucher.debit_amount >= request.min_amount)
        if request.max_amount is not None:
            stmt = stmt.where(Voucher.debit_amount <= request.max_amount)
        if request.date_from:
            stmt = stmt.where(Voucher.voucher_date >= request.date_from)
        if request.date_to:
            stmt = stmt.where(Voucher.voucher_date <= request.date_to)

        result = await db.execute(stmt)
        all_vouchers = result.scalars().all()
        total_count = len(all_vouchers)

        # 2. 执行抽样
        sample_size = min(request.sample_size, total_count)
        sampled = []

        if request.method == "random":
            sampled = self._random_sampling(all_vouchers, sample_size)
        elif request.method == "systematic":
            sampled = self._systematic_sampling(all_vouchers, sample_size)
        elif request.method == "risk_based":
            sampled = self._risk_based_sampling(all_vouchers, sample_size)
        else:
            sampled = self._random_sampling(all_vouchers, sample_size)

        # 3. 标记被抽中的凭证
        sampled_ids = [v.id for v in sampled]
        for voucher in all_vouchers:
            if voucher.id in sampled_ids:
                voucher.is_sampled = 1
                voucher.sampling_method = request.method
            else:
                voucher.is_sampled = 0
                voucher.sampling_method = None
        await db.flush()

        return SamplingResponse(
            method=request.method,
            total_vouchers=total_count,
            sample_size=sample_size,
            sampled_vouchers=sampled,
            sampling_criteria={
                "ledger_id": request.ledger_id,
                "min_amount": request.min_amount,
                "max_amount": request.max_amount,
                "date_from": request.date_from,
                "date_to": request.date_to
            }
        )

    def _random_sampling(self, vouchers: List[Voucher], sample_size: int) -> List[Voucher]:
        """随机抽样"""
        return random.sample(vouchers, sample_size) if sample_size <= len(vouchers) else vouchers

    def _systematic_sampling(self, vouchers: List[Voucher], sample_size: int) -> List[Voucher]:
        """系统抽样（等距抽样）"""
        if sample_size >= len(vouchers):
            return vouchers

        interval = len(vouchers) / sample_size
        start = random.randint(0, int(interval) - 1)
        sampled = []
        for i in range(sample_size):
            idx = int(start + i * interval)
            if idx < len(vouchers):
                sampled.append(vouchers[idx])
        return sampled

    def _risk_based_sampling(self, vouchers: List[Voucher], sample_size: int) -> List[Voucher]:
        """风险导向抽样（金额越大，被抽中概率越高）"""
        if sample_size >= len(vouchers):
            return vouchers

        # 按金额排序，金额大的优先
        sorted_vouchers = sorted(vouchers, key=lambda v: v.debit_amount, reverse=True)

        # 取前30%为大额，必选；其余随机
        mandatory_count = min(max(1, int(sample_size * 0.3)), len(sorted_vouchers))
        mandatory = sorted_vouchers[:mandatory_count]

        remaining = sorted_vouchers[mandatory_count:]
        extra_count = sample_size - mandatory_count
        if extra_count > 0 and remaining:
            extra = random.sample(remaining, min(extra_count, len(remaining)))
        else:
            extra = []

        return mandatory + extra


class AttachmentService:
    """附件服务"""

    async def get_list(
        self, db: AsyncSession, firm_id: int,
        page: int = 1, page_size: int = 20,
        project_id: Optional[int] = None,
        attachment_type: Optional[str] = None
    ) -> tuple[List[Attachment], int]:
        stmt = select(Attachment).where(Attachment.firm_id == firm_id, Attachment.status == 1)
        if project_id:
            stmt = stmt.where(Attachment.project_id == project_id)
        if attachment_type:
            stmt = stmt.where(Attachment.attachment_type == attachment_type)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await db.execute(count_stmt)).scalar()

        stmt = stmt.order_by(Attachment.id.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        return result.scalars().all(), total

    async def create(self, db: AsyncSession, firm_id: int, data: AttachmentCreate, uploaded_by: int) -> Attachment:
        attachment = Attachment(
            firm_id=firm_id,
            uploaded_by=uploaded_by,
            **data.model_dump()
        )
        db.add(attachment)
        await db.flush()
        await db.refresh(attachment)
        return attachment

    async def delete(self, db: AsyncSession, attachment_id: int) -> bool:
        stmt = select(Attachment).where(Attachment.id == attachment_id)
        result = await db.execute(stmt)
        attachment = result.scalar_one_or_none()
        if not attachment:
            return False
        attachment.status = 0
        await db.flush()
        return True

    async def update_ocr_result(self, db: AsyncSession, attachment_id: int, ocr_status: str, ocr_result: Optional[str] = None):
        """更新OCR识别结果"""
        stmt = select(Attachment).where(Attachment.id == attachment_id)
        result = await db.execute(stmt)
        attachment = result.scalar_one_or_none()
        if attachment:
            attachment.ocr_status = ocr_status
            if ocr_result:
                attachment.ocr_result = ocr_result
            await db.flush()


# 服务实例
ledger_service = LedgerService()
voucher_service = VoucherService()
sampling_service = SamplingService()
attachment_service = AttachmentService()
