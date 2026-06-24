<template>
  <div class="report-list-page">
    <div class="page-header">
      <h2>报告管理</h2>
      <el-button type="primary" @click="$router.push('/report/generate')">
        <el-icon><Plus /></el-icon>生成新报告
      </el-button>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row" v-if="stats">
      <el-row :gutter="16">
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-value">{{ stats.total || 0 }}</div>
            <div class="stat-label">报告总数</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card draft">
            <div class="stat-value">{{ stats.by_status?.draft || 0 }}</div>
            <div class="stat-label">草稿</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card published">
            <div class="stat-value">{{ stats.by_status?.published || 0 }}</div>
            <div class="stat-label">已发布</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card archived">
            <div class="stat-value">{{ stats.by_status?.archived || 0 }}</div>
            <div class="stat-label">已归档</div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="filters.status" placeholder="状态筛选" clearable @change="fetchReports">
        <el-option label="草稿" :value="1" />
        <el-option label="已发布" :value="2" />
        <el-option label="已归档" :value="3" />
      </el-select>
      <el-button @click="fetchReports" :icon="Refresh">刷新</el-button>
    </div>

    <!-- 报告列表 -->
    <el-table :data="reports" v-loading="loading" stripe>
      <el-table-column prop="title" label="报告标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="ai_model" label="AI模型" width="120">
        <template #default="{ row }">
          <el-tag size="small" type="info">{{ row.ai_model || '-' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="format" label="格式" width="80" align="center">
        <template #default="{ row }">
          <el-tag size="small">{{ row.format?.toUpperCase() }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="ai_summary" label="AI摘要" min-width="250" show-overflow-tooltip />
      <el-table-column prop="created_at" label="生成时间" width="170">
        <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="320" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="handleDetail(row)">详情</el-button>
          <el-button size="small" @click="handleViewHtml(row)">预览</el-button>
          <el-dropdown trigger="click" @command="(cmd) => handleCommand(cmd, row)" style="margin-left: 8px;">
            <el-button size="small">更多<el-icon class="el-icon--right"><ArrowDown /></el-icon></el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item v-if="row.status === 1" command="publish">发布</el-dropdown-item>
                <el-dropdown-item v-if="row.status === 2" command="archive">归档</el-dropdown-item>
                <el-dropdown-item v-if="row.status === 3" command="draft">恢复草稿</el-dropdown-item>
                <el-dropdown-item command="regenerate" divided>重新生成</el-dropdown-item>
                <el-dropdown-item command="delete" style="color: #f56c6c;">删除</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-bar" v-if="total > 0">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @current-change="fetchReports"
        @size-change="fetchReports"
      />
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="报告详情" width="900px">
      <div v-if="currentReport">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="报告标题">{{ currentReport.title }}</el-descriptions-item>
          <el-descriptions-item label="AI模型">{{ currentReport.ai_model || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="statusType(currentReport.status)" size="small">{{ statusLabel(currentReport.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="格式">{{ currentReport.format?.toUpperCase() }}</el-descriptions-item>
          <el-descriptions-item label="生成时间">{{ formatTime(currentReport.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(currentReport.updated_at) }}</el-descriptions-item>
        </el-descriptions>
        <div v-if="currentReport.ai_summary" class="ai-summary-section">
          <h4>AI摘要</h4>
          <pre>{{ currentReport.ai_summary }}</pre>
        </div>
      </div>
    </el-dialog>

    <!-- HTML预览弹窗 -->
    <el-dialog v-model="previewVisible" title="报告预览" width="95%">
      <div class="html-preview" v-html="previewHtml"></div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, ArrowDown } from '@element-plus/icons-vue'
import {
  getReports,
  getReportDetail,
  updateReportStatus,
  deleteReport,
  regenerateReport,
  getReportStatistics,
} from '@/api/report'

const router = useRouter()
const loading = ref(false)
const reports = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const stats = ref(null)

const filters = reactive({ status: null })

const detailVisible = ref(false)
const currentReport = ref(null)
const previewVisible = ref(false)
const previewHtml = ref('')

const formatTime = (t) => t ? new Date(t).toLocaleString('zh-CN') : '-'

const statusLabel = (s) => ({ 1: '草稿', 2: '已发布', 3: '已归档' }[s] || '未知')
const statusType = (s) => ({ 1: 'info', 2: 'success', 3: 'warning' }[s] || 'info')

const fetchReports = async () => {
  loading.value = true
  try {
    const res = await getReports({
      firm_id: 1,
      page: page.value,
      page_size: pageSize.value,
      status: filters.status || undefined,
    })
    reports.value = res.data?.data || []
    total.value = res.data?.total || 0
  } catch (e) {
    console.error('获取报告列表失败', e)
  } finally {
    loading.value = false
  }
}

const fetchStats = async () => {
  try {
    const res = await getReportStatistics({ firm_id: 1 })
    stats.value = res.data || {}
  } catch {
    stats.value = null
  }
}

const handleDetail = async (row) => {
  try {
    const res = await getReportDetail(row.id)
    currentReport.value = res.data
    detailVisible.value = true
  } catch {
    ElMessage.error('获取详情失败')
  }
}

const handleViewHtml = async (row) => {
  try {
    const res = await getReportDetail(row.id)
    previewHtml.value = res.data?.content_html || '<p>无内容</p>'
    previewVisible.value = true
  } catch {
    ElMessage.error('获取报告内容失败')
  }
}

const handleCommand = async (cmd, row) => {
  if (cmd === 'publish') {
    await changeStatus(row, 2)
  } else if (cmd === 'archive') {
    await changeStatus(row, 3)
  } else if (cmd === 'draft') {
    await changeStatus(row, 1)
  } else if (cmd === 'regenerate') {
    try {
      await ElMessageBox.confirm('确定使用最新数据重新生成此报告？', '重新生成', { type: 'warning' })
      await regenerateReport(row.id)
      ElMessage.success('报告重新生成成功')
      fetchReports()
    } catch (e) {
      if (e !== 'cancel') ElMessage.error(e.response?.data?.message || '重新生成失败')
    }
  } else if (cmd === 'delete') {
    try {
      await ElMessageBox.confirm(`确定删除报告「${row.title}」？`, '删除确认', { type: 'warning' })
      await deleteReport(row.id)
      ElMessage.success('报告删除成功')
      fetchReports()
      fetchStats()
    } catch (e) {
      if (e !== 'cancel') ElMessage.error(e.response?.data?.message || '删除失败')
    }
  }
}

const changeStatus = async (row, status) => {
  try {
    await updateReportStatus(row.id, status)
    ElMessage.success('状态更新成功')
    fetchReports()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '状态更新失败')
  }
}

onMounted(() => {
  fetchReports()
  fetchStats()
})
</script>

<style scoped>
.report-list-page {
  padding: 20px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
}
.stats-row {
  margin-bottom: 20px;
}
.stat-card {
  text-align: center;
}
.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}
.stat-card.draft .stat-value { color: #909399; }
.stat-card.published .stat-value { color: #67c23a; }
.stat-card.archived .stat-value { color: #e6a23c; }
.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}
.filter-bar {
  margin-bottom: 16px;
  display: flex;
  gap: 12px;
}
.pagination-bar {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
.ai-summary-section {
  margin-top: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
}
.ai-summary-section h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
}
.ai-summary-section pre {
  margin: 0;
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.6;
  color: #606266;
}
.html-preview {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 20px;
  max-height: 600px;
  overflow-y: auto;
  background: #fff;
}
</style>
