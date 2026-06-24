<template>
  <div class="voucher-page">
    <div class="page-header">
      <h2>凭证管理</h2>
      <div class="header-actions">
        <el-button @click="handleSmartSample">
          <el-icon><MagicStick /></el-icon>
          智能抽凭
        </el-button>
        <el-button type="primary" @click="handleExport">
          <el-icon><Download /></el-icon>
          导出
        </el-button>
      </div>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="账套">
          <el-select v-model="filterForm.ledger_id" placeholder="选择账套" clearable style="width: 200px">
            <el-option label="XX集团母公司账套" :value="1" />
            <el-option label="YY科技账套" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="凭证字号">
          <el-input v-model="filterForm.voucher_no" placeholder="如：记-001" clearable style="width: 140px" />
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker v-model="filterForm.date_range" type="daterange" start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" style="width: 240px" />
        </el-form-item>
        <el-form-item label="科目">
          <el-input v-model="filterForm.account" placeholder="科目名称/编码" clearable style="width: 160px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 凭证列表 -->
    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="voucherList" stripe show-summary :summary-method="getSummary">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="voucher_no" label="凭证字号" width="120" />
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column prop="summary" label="摘要" min-width="250" show-overflow-tooltip />
        <el-table-column prop="account_code" label="科目编码" width="110" />
        <el-table-column prop="account_name" label="科目名称" width="160" />
        <el-table-column prop="debit" label="借方金额" width="140" align="right">
          <template #default="{ row }">
            <span v-if="row.debit" class="amount">{{ formatMoney(row.debit) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="credit" label="贷方金额" width="140" align="right">
          <template #default="{ row }">
            <span v-if="row.credit" class="amount">{{ formatMoney(row.credit) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="AI风险" width="100">
          <template #default="{ row }">
            <AIFeatureSlot feature-type="voucher_analysis" label="AI分析" :biz-id="row.id" biz-type="voucher" size="small" :show-label="false" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" :page-sizes="[50, 100, 200, 500]" layout="total, sizes, prev, pager, next, jumper" @size-change="fetchList" @current-change="fetchList" />
      </div>
    </el-card>

    <!-- 智能抽凭对话框 -->
    <el-dialog v-model="sampleDialogVisible" title="智能抽凭" width="500px">
      <el-form :model="sampleForm" label-width="100px">
        <el-form-item label="抽样方法">
          <el-radio-group v-model="sampleForm.method">
            <el-radio label="random">随机抽样</el-radio>
            <el-radio label="systematic">系统抽样</el-radio>
            <el-radio label="risk_based">风险导向</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="抽样数量">
          <el-input-number v-model="sampleForm.count" :min="10" :max="500" :step="10" />
        </el-form-item>
        <el-form-item label="金额下限">
          <el-input v-model="sampleForm.min_amount" placeholder="可选，元" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="sampleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="executeSample">执行抽样</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'
import { getVoucherList } from '@/api/material'

const loading = ref(false)
const total = ref(0)
const voucherList = ref([])
const filterForm = reactive({ ledger_id: '', voucher_no: '', date_range: null, account: '' })
const pagination = reactive({ page: 1, pageSize: 100 })
const sampleDialogVisible = ref(false)
const sampleForm = reactive({ method: 'risk_based', count: 50, min_amount: '' })

function formatMoney(val) {
  return val ? Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2 }) : '0.00'
}

function getSummary({ columns, data }) {
  const sums = []
  columns.forEach((column, index) => {
    if (index === 0) { sums[index] = '合计'; return }
    if (column.property === 'debit') {
      sums[index] = formatMoney(data.reduce((s, r) => s + (Number(r.debit) || 0), 0))
    } else if (column.property === 'credit') {
      sums[index] = formatMoney(data.reduce((s, r) => s + (Number(r.credit) || 0), 0))
    } else {
      sums[index] = ''
    }
  })
  return sums
}

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...filterForm,
    }
    const res = await getVoucherList(params)
    voucherList.value = res.data?.items || res.data || []
    total.value = res.data?.total || res.total || 0
  } catch (e) {
    console.error('获取凭证列表失败:', e)
    voucherList.value = []
    total.value = 0
  } finally { loading.value = false }
}

function handleReset() {
  Object.assign(filterForm, { ledger_id: '', voucher_no: '', date_range: null, account: '' })
  fetchList()
}

function handleSmartSample() { sampleDialogVisible.value = true }
function executeSample() { sampleDialogVisible.value = false; ElMessage.success(`已按${sampleForm.method === 'risk_based' ? '风险导向' : sampleForm.method === 'random' ? '随机' : '系统'}抽样抽取${sampleForm.count}笔凭证`) }
function handleExport() { ElMessage.info('导出功能开发中') }
function handleDetail(row) { ElMessage.info(`查看凭证详情: ${row.voucher_no}`) }

onMounted(fetchList)
</script>

<style scoped>
.voucher-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.header-actions { display: flex; gap: 12px; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
.amount { font-family: 'Courier New', monospace; }
</style>
