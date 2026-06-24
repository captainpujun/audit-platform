<template>
  <div class="alert-records-page">
    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value">{{ stats.total || 0 }}</div>
          <div class="stat-label">告警总数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card warning">
          <div class="stat-value">{{ stats.pending || 0 }}</div>
          <div class="stat-label">待处理</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card success">
          <div class="stat-value">{{ acknowledgedCount }}</div>
          <div class="stat-label">已确认</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card info">
          <div class="stat-value">{{ ignoredCount }}</div>
          <div class="stat-label">已忽略</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 筛选条件 -->
    <div class="filter-bar">
      <el-select v-model="queryForm.severity" placeholder="严重程度" clearable style="width: 130px" @change="fetchList">
        <el-option label="低" :value="1" />
        <el-option label="中" :value="2" />
        <el-option label="高" :value="3" />
        <el-option label="紧急" :value="4" />
      </el-select>
      <el-select v-model="queryForm.status" placeholder="处理状态" clearable style="width: 130px" @change="fetchList">
        <el-option label="未处理" :value="1" />
        <el-option label="已确认" :value="2" />
        <el-option label="已忽略" :value="3" />
      </el-select>
      <el-button @click="fetchList" :icon="Refresh">刷新</el-button>
    </div>

    <!-- 告警列表 -->
    <el-table :data="tableData" v-loading="loading" stripe border style="width: 100%">
      <el-table-column prop="severity" label="级别" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="severityType(row.severity)" size="small" effect="dark">
            {{ severityLabel(row.severity) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="title" label="告警标题" min-width="220" show-overflow-tooltip />
      <el-table-column prop="source_module" label="来源模块" width="110">
        <template #default="{ row }">
          <el-tag size="small" type="info">{{ moduleLabel(row.source_module) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="触发时间" width="170">
        <template #default="{ row }">
          {{ formatTime(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showDetail(row)">详情</el-button>
          <el-button
            v-if="row.status === 1"
            type="success" link size="small"
            @click="handleAcknowledge(row)"
          >确认</el-button>
          <el-button
            v-if="row.status === 1"
            type="warning" link size="small"
            @click="handleIgnore(row)"
          >忽略</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-wrap">
      <el-pagination
        v-model:current-page="queryForm.page"
        v-model:page-size="queryForm.page_size"
        :page-sizes="[20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchList"
        @current-change="fetchList"
      />
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="告警详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="告警标题" :span="2">{{ detail.title }}</el-descriptions-item>
        <el-descriptions-item label="严重程度">
          <el-tag :type="severityType(detail.severity)" size="small" effect="dark">
            {{ severityLabel(detail.severity) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="处理状态">
          <el-tag :type="statusType(detail.status)" size="small">{{ statusLabel(detail.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="来源模块">{{ moduleLabel(detail.source_module) }}</el-descriptions-item>
        <el-descriptions-item label="触发时间">{{ formatTime(detail.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="告警详情" :span="2">
          <pre class="detail-content">{{ detail.content }}</pre>
        </el-descriptions-item>
        <el-descriptions-item v-if="detail.acknowledged_by" label="确认人ID">{{ detail.acknowledged_by }}</el-descriptions-item>
        <el-descriptions-item v-if="detail.acknowledged_at" label="确认时间">{{ formatTime(detail.acknowledged_at) }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getAlertRecords, acknowledgeAlert, ignoreAlert, getAlertStatistics,
} from '@/api/alert'

// 统计
const stats = ref({})
const acknowledgedCount = computed(() => stats.value.by_status?.[2] || 0)
const ignoredCount = computed(() => stats.value.by_status?.[3] || 0)

async function fetchStats() {
  try {
    const res = await getAlertStatistics({ firm_id: 1 })
    stats.value = res.data?.data || res.data || {}
  } catch { /* ignore */ }
}

// 列表
const queryForm = reactive({ firm_id: 1, severity: null, status: null, page: 1, page_size: 20 })
const tableData = ref([])
const total = ref(0)
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const res = await getAlertRecords(queryForm)
    const data = res.data?.data || res.data
    tableData.value = data?.data || data || []
    total.value = data?.total || 0
  } finally {
    loading.value = false
  }
  fetchStats()
}

// 详情
const detailVisible = ref(false)
const detail = ref({})

function showDetail(row) {
  detail.value = row
  detailVisible.value = true
}

// 确认
async function handleAcknowledge(row) {
  try {
    await ElMessageBox.confirm('确认该告警？', '确认操作')
    await acknowledgeAlert(row.id)
    ElMessage.success('已确认')
    fetchList()
  } catch { /* cancelled */ }
}

// 忽略
async function handleIgnore(row) {
  try {
    await ElMessageBox.confirm('忽略该告警？', '确认操作')
    await ignoreAlert(row.id)
    ElMessage.success('已忽略')
    fetchList()
  } catch { /* cancelled */ }
}

// 辅助函数
const SEVERITY_LABELS = { 1: '低', 2: '中', 3: '高', 4: '紧急' }
const SEVERITY_TYPES = { 1: 'info', 2: 'warning', 3: 'danger', 4: 'danger' }
const STATUS_LABELS = { 1: '未处理', 2: '已确认', 3: '已忽略' }
const STATUS_TYPES = { 1: 'danger', 2: 'success', 3: 'info' }
const MODULE_LABELS = { inventory: '库存分析', workpaper: '审计底稿', voucher: '凭证管理', rectification: '错报整改' }

function severityLabel(s) { return SEVERITY_LABELS[s] || s }
function severityType(s) { return SEVERITY_TYPES[s] || '' }
function statusLabel(s) { return STATUS_LABELS[s] || s }
function statusType(s) { return STATUS_TYPES[s] || '' }
function moduleLabel(m) { return MODULE_LABELS[m] || m || '-' }
function formatTime(t) {
  if (!t) return '-'
  return t.replace('T', ' ').substring(0, 19)
}

onMounted(() => {
  fetchList()
  fetchStats()
})
</script>

<style scoped>
.alert-records-page { padding: 0; }
.stats-row { margin-bottom: 16px; }
.stat-card { text-align: center; }
.stat-card .stat-value { font-size: 28px; font-weight: 700; color: #303133; }
.stat-card.warning .stat-value { color: #e6a23c; }
.stat-card.success .stat-value { color: #67c23a; }
.stat-card.info .stat-value { color: #909399; }
.stat-card .stat-label { font-size: 13px; color: #909399; margin-top: 4px; }
.filter-bar { display: flex; gap: 12px; align-items: center; margin-bottom: 16px; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
.detail-content {
  white-space: pre-wrap; word-break: break-all; font-size: 13px;
  background: #f5f7fa; padding: 8px 12px; border-radius: 4px; margin: 0;
}
</style>
