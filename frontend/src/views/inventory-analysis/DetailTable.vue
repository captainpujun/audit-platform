<template>
  <div class="detail-table">
    <!-- 筛选栏 -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="审计项目">
          <el-select v-model="filterForm.projectId" placeholder="选择项目" clearable style="width: 200px">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="分析期间">
          <el-date-picker v-model="filterForm.period" type="month" placeholder="选择月份" value-format="YYYY-MM" style="width: 140px" />
        </el-form-item>
        <el-form-item label="周转类型">
          <el-select v-model="filterForm.turnoverType" placeholder="全部" clearable style="width: 120px">
            <el-option label="首次采购" value="首次采购" />
            <el-option label="不动销" value="不动销" />
            <el-option label="慢周转" value="慢周转" />
            <el-option label="正常" value="正常" />
          </el-select>
        </el-form-item>
        <el-form-item label="效期分段">
          <el-select v-model="filterForm.expirySegment" placeholder="全部" clearable style="width: 120px">
            <el-option label="已过期" value="已过期" />
            <el-option label="0-6个月" value="0-6个月" />
            <el-option label="7-9个月" value="7-9个月" />
            <el-option label="9个月以上" value="9个月以上" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="商品名称/编码" clearable style="width: 160px" @keyup.enter="handleSearch" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :disabled="!filterForm.projectId || !filterForm.period">查询</el-button>
          <el-button @click="handleExport" :disabled="!filterForm.projectId || !filterForm.period">导出Excel</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 明细表格 -->
    <el-card shadow="never">
      <el-table :data="tableData" v-loading="loading" border stripe max-height="600" style="width: 100%"
        :row-class-name="tableRowClassName"
      >
        <el-table-column type="index" label="排名" width="60" align="center" />
        <el-table-column prop="product_code" label="商品编码" width="110" fixed />
        <el-table-column prop="product_name" label="商品名称" min-width="160" show-overflow-tooltip fixed />
        <el-table-column prop="category" label="品类" width="90" />

        <el-table-column label="库存余额" align="center">
          <el-table-column prop="closing_stock_financial" label="期末_财务" width="110" align="right">
            <template #default="{ row }">{{ formatNum(row.closing_stock_financial) }}</template>
          </el-table-column>
          <el-table-column prop="closing_stock_business" label="期末_业务" width="110" align="right">
            <template #default="{ row }">{{ formatNum(row.closing_stock_business) }}</template>
          </el-table-column>
          <el-table-column prop="stock_diff" label="差异" width="100" align="right">
            <template #default="{ row }">
              <span :style="{ color: row.stock_diff !== 0 ? '#f56c6c' : '#67c23a', fontWeight: 600 }">
                {{ formatNum(row.stock_diff) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="stock_diff_flag" label="差异标记" width="80" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.stock_diff_flag" type="danger" size="small">{{ row.stock_diff_flag }}</el-tag>
            </template>
          </el-table-column>
        </el-table-column>

        <el-table-column label="效期分析" align="center">
          <el-table-column prop="expiry_segment" label="效期分段" width="90" align="center">
            <template #default="{ row }">
              <el-tag :type="expiryTagType(row.expiry_segment)" size="small">{{ row.expiry_segment || '-' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="months_to_expiry" label="距过期月" width="80" align="right" />
          <el-table-column prop="depreciation_amount" label="跌价计提" width="110" align="right">
            <template #default="{ row }">{{ formatNum(row.depreciation_amount) }}</template>
          </el-table-column>
          <el-table-column prop="supplier_deductible" label="供应商可扣" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.supplier_deductible) }}</template>
          </el-table-column>
          <el-table-column prop="net_depreciation" label="净跌价" width="110" align="right">
            <template #default="{ row }">
              <span style="color: #f56c6c; font-weight: 600;">{{ formatNum(row.net_depreciation) }}</span>
            </template>
          </el-table-column>
        </el-table-column>

        <el-table-column label="周转分析" align="center">
          <el-table-column prop="turnover_type" label="周转类型" width="90" align="center">
            <template #default="{ row }">
              <el-tag :type="turnoverTagType(row.turnover_type)" size="small">{{ row.turnover_type || '-' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="turnover_days" label="周转天数" width="90" align="right">
            <template #default="{ row }">{{ row.turnover_days != null ? row.turnover_days.toFixed(1) : '-' }}</template>
          </el-table-column>
          <el-table-column prop="stock_share" label="库存占比%" width="90" align="right">
            <template #default="{ row }">{{ row.stock_share != null ? row.stock_share.toFixed(2) + '%' : '-' }}</template>
          </el-table-column>
        </el-table-column>

        <el-table-column label="采购额" align="center">
          <el-table-column prop="purchases_current" label="分析月" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.purchases_current) }}</template>
          </el-table-column>
          <el-table-column prop="purchases_prev1" label="前1月" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.purchases_prev1) }}</template>
          </el-table-column>
          <el-table-column prop="purchases_prev2" label="前2月" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.purchases_prev2) }}</template>
          </el-table-column>
        </el-table-column>

        <el-table-column label="销售成本" align="center">
          <el-table-column prop="sales_cost_current" label="分析月" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.sales_cost_current) }}</template>
          </el-table-column>
          <el-table-column prop="sales_cost_prev1" label="前1月" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.sales_cost_prev1) }}</template>
          </el-table-column>
          <el-table-column prop="sales_cost_prev2" label="前2月" width="100" align="right">
            <template #default="{ row }">{{ formatNum(row.sales_cost_prev2) }}</template>
          </el-table-column>
        </el-table-column>
      </el-table>

      <el-pagination
        class="pagination"
        :current-page="page"
        :page-size="pageSize"
        :total="total"
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="handlePageChange"
        @size-change="handleSizeChange"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getDetail, exportAnalysis } from '@/api/inventory'
import { getProjectList } from '@/api/project'

const filterForm = reactive({
  projectId: null,
  period: '',
  turnoverType: '',
  expirySegment: '',
  keyword: '',
})
const projectList = ref([])
const tableData = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

function formatNum(v) {
  if (v == null) return '-'
  return Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function expiryTagType(seg) {
  if (seg === '已过期') return 'danger'
  if (seg === '0-6个月') return 'warning'
  if (seg === '7-9个月') return ''
  return 'success'
}

function turnoverTagType(type) {
  if (type === '不动销') return 'danger'
  if (type === '慢周转') return 'warning'
  if (type === '首次采购') return 'info'
  return 'success'
}

function tableRowClassName({ row }) {
  if (row.turnover_type === '不动销' || row.expiry_segment === '已过期') return 'danger-row'
  if (row.turnover_type === '慢周转') return 'warning-row'
  return ''
}

onMounted(async () => {
  try {
    const res = await getProjectList({ page: 1, page_size: 100 })
    projectList.value = res.data || []
  } catch { /* ignore */ }
})

function handleSearch() {
  page.value = 1
  loadData()
}

function handlePageChange(p) {
  page.value = p
  loadData()
}

function handleSizeChange(s) {
  pageSize.value = s
  page.value = 1
  loadData()
}

async function loadData() {
  if (!filterForm.projectId || !filterForm.period) return
  loading.value = true
  try {
    const params = {
      project_id: filterForm.projectId,
      period: filterForm.period,
      page: page.value,
      page_size: pageSize.value,
    }
    if (filterForm.turnoverType) params.turnover_type = filterForm.turnoverType
    if (filterForm.expirySegment) params.expiry_segment = filterForm.expirySegment
    if (filterForm.keyword) params.keyword = filterForm.keyword

    const res = await getDetail(params)
    tableData.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    ElMessage.error('加载失败')
    tableData.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function handleExport() {
  try {
    const res = await exportAnalysis(filterForm.projectId, filterForm.period)
    const blob = new Blob([res], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `inventory_analysis_${filterForm.period}.xlsx`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch {
    ElMessage.error('导出失败')
  }
}
</script>

<style scoped>
.detail-table {
  padding: 0;
}
.filter-card {
  margin-bottom: 20px;
}
.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
:deep(.danger-row) {
  background-color: #fef0f0 !important;
}
:deep(.warning-row) {
  background-color: #fdf6ec !important;
}
</style>
