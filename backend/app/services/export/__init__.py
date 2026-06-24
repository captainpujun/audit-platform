"""
智审慧计 - 通用导出服务
支持 Excel / CSV 格式，可扩展 PDF
"""
import csv
import io
from typing import List, Dict, Any, Optional
from io import BytesIO

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from fastapi.responses import StreamingResponse


# 预定义导出模板
EXPORT_TEMPLATES = {
    "inventory_product": {
        "label": "库存商品清单",
        "module": "inventory_analysis",
        "columns": [
            {"key": "product_code", "title": "商品编码", "width": 15},
            {"key": "product_name", "title": "商品名称", "width": 25},
            {"key": "category", "title": "品类", "width": 12},
            {"key": "brand", "title": "品牌", "width": 12},
            {"key": "specification", "title": "规格型号", "width": 15},
            {"key": "unit", "title": "单位", "width": 8},
        ],
    },
    "inventory_ledger": {
        "label": "进销存台账",
        "module": "inventory_analysis",
        "columns": [
            {"key": "product_code", "title": "商品编码", "width": 15},
            {"key": "product_name", "title": "商品名称", "width": 25},
            {"key": "period", "title": "期间", "width": 10},
            {"key": "opening_stock", "title": "期初库存", "width": 15},
            {"key": "purchases", "title": "采购额", "width": 15},
            {"key": "sales", "title": "销售额", "width": 15},
            {"key": "closing_stock", "title": "期末库存", "width": 15},
        ],
    },
    "audit_project": {
        "label": "审计项目列表",
        "module": "audit_project",
        "columns": [
            {"key": "project_code", "title": "项目编号", "width": 15},
            {"key": "project_name", "title": "项目名称", "width": 30},
            {"key": "client_name", "title": "被审计单位", "width": 20},
            {"key": "project_type", "title": "项目类型", "width": 12},
            {"key": "status", "title": "状态", "width": 10},
            {"key": "start_date", "title": "开始日期", "width": 12},
            {"key": "end_date", "title": "结束日期", "width": 12},
        ],
    },
    "voucher_list": {
        "label": "凭证清单",
        "module": "audit_material",
        "columns": [
            {"key": "voucher_no", "title": "凭证号", "width": 12},
            {"key": "voucher_date", "title": "日期", "width": 12},
            {"key": "summary", "title": "摘要", "width": 30},
            {"key": "account_code", "title": "科目编码", "width": 12},
            {"key": "account_name", "title": "科目名称", "width": 20},
            {"key": "debit_amount", "title": "借方金额", "width": 15},
            {"key": "credit_amount", "title": "贷方金额", "width": 15},
        ],
    },
    "workpaper_list": {
        "label": "底稿清单",
        "module": "audit_workpaper",
        "columns": [
            {"key": "workpaper_code", "title": "底稿编号", "width": 15},
            {"key": "title", "title": "底稿标题", "width": 30},
            {"key": "workpaper_type", "title": "类型", "width": 12},
            {"key": "status", "title": "状态", "width": 10},
            {"key": "creator", "title": "编制人", "width": 10},
            {"key": "reviewer", "title": "复核人", "width": 10},
            {"key": "created_at", "title": "创建时间", "width": 16},
        ],
    },
    "operation_log": {
        "label": "操作日志",
        "module": "system",
        "columns": [
            {"key": "id", "title": "ID", "width": 8},
            {"key": "operator", "title": "操作人", "width": 12},
            {"key": "op_type", "title": "操作类型", "width": 10},
            {"key": "module", "title": "模块", "width": 12},
            {"key": "description", "title": "操作描述", "width": 40},
            {"key": "ip_address", "title": "IP地址", "width": 15},
            {"key": "created_at", "title": "操作时间", "width": 18},
        ],
    },
}


class ExportService:
    """通用导出服务"""

    def get_template(self, template_name: str) -> Optional[Dict]:
        """获取预定义模板"""
        return EXPORT_TEMPLATES.get(template_name)

    def list_templates(self) -> List[Dict]:
        """获取所有可用模板"""
        return [
            {"name": name, "label": info["label"], "module": info["module"]}
            for name, info in EXPORT_TEMPLATES.items()
        ]

    def export_excel(
        self,
        data: List[Dict[str, Any]],
        columns: List[Dict[str, Any]],
        filename: str = "export",
        sheet_name: str = "Sheet1",
        title: Optional[str] = None,
    ) -> StreamingResponse:
        """
        导出 Excel 文件

        Args:
            data: 数据列表，每个元素为一行字典
            columns: 列配置 [{"key": "name", "title": "姓名", "width": 20}]
            filename: 文件名（不含扩展名）
            sheet_name: 工作表名
            title: 可选标题行
        """
        wb = openpyxl.Workbook(write_only=True)
        ws = wb.create_sheet(title=sheet_name)

        # 样式
        header_font = Font(bold=True, size=11, color="FFFFFF")
        header_fill = PatternFill(start_color="2F75B5", end_color="2F75B5", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # 标题行
        if title:
            ws.append([title])
            # 设置标题样式
            title_row = ws.row_dimensions[1]
            title_row.height = 30

        # 表头
        headers = [col["title"] for col in columns]
        ws.append(headers)

        # 设置列宽和表头样式
        for i, col in enumerate(columns, 1):
            col_letter = openpyxl.utils.get_column_letter(i)
            ws.column_dimensions[col_letter].width = col.get("width", 15)

        # 写入数据（分批处理大数据量）
        for row_data in data:
            row = []
            for col in columns:
                value = row_data.get(col["key"], "")
                # 处理 None 值
                if value is None:
                    value = ""
                row.append(value)
            ws.append(row)

        # 保存到 BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}.xlsx"'
            },
        )

    def export_csv(
        self,
        data: List[Dict[str, Any]],
        columns: List[Dict[str, Any]],
        filename: str = "export",
    ) -> StreamingResponse:
        """
        导出 CSV 文件（UTF-8 BOM，兼容 Excel 打开不乱码）
        """
        output = io.StringIO()
        # 写入 BOM
        output.write("\ufeff")

        writer = csv.writer(output)
        # 表头
        writer.writerow([col["title"] for col in columns])
        # 数据
        for row_data in data:
            row = []
            for col in columns:
                value = row_data.get(col["key"], "")
                if value is None:
                    value = ""
                row.append(str(value))
            writer.writerow(row)

        output.seek(0)

        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}.csv"'
            },
        )

    def do_export(
        self,
        data: List[Dict[str, Any]],
        columns: List[Dict[str, Any]],
        filename: str = "export",
        fmt: str = "xlsx",
        sheet_name: str = "Sheet1",
        title: Optional[str] = None,
    ) -> StreamingResponse:
        """统一导出入口"""
        if fmt == "csv":
            return self.export_csv(data, columns, filename)
        else:
            return self.export_excel(data, columns, filename, sheet_name, title)


export_service = ExportService()
