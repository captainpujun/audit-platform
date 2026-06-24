<template>
  <div class="ai-tasks">
    <div class="page-header">
      <h2>AI任务</h2>
    </div>

    <el-card shadow="never" class="list-card">
      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-select v-model="filters.task_type" placeholder="任务类型" clearable size="small" style="width: 140px" @change="fetchList">
          <el-option v-for="(label, key) in typeMap" :key="key" :label="label" :value="key" />
        </el-select>
        <el-select v-model="filters.status" placeholder="状态" clearable size="small" style="width: 120px" @change="fetchList">
          <el-option v-for="(label, key) in statusMap" :key="key" :label="label" :value="key" />
        </el-select>
        <el-button size="small" @click="fetchList">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>

      <el-table v-loading="loading" :data="taskList" stripe>
        <el-table-column prop="id" label="任务ID" width="80" />
        <el-table-column prop="task_type" label="任务类型" width="130">
          <template #default="{ row }">
            <el-tag size="small">{{ typeMap[row.task_type] || row.task_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="task_name" label="任务名称" min-width="250" />
        <el-table-column prop="task_status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.task_status)" size="small">
              {{ statusMap[row.task_status] || '未知' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="model_code" label="模型" width="150" />
        <el-table-column prop="tokens_used" label="Token消耗" width="100" />
        <el-table-column prop="latency_ms" label="耗时(ms)" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleView(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-bar">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchList"
          @current-change="fetchList"
        />
      </div>
    </el-card>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="任务详情" width="600px">
      <el-descriptions :column="2" border v-if="currentTask">
        <el-descriptions-item label="任务ID">{{ currentTask.id }}</el-descriptions-item>
        <el-descriptions-item label="任务类型">{{ typeMap[currentTask.task_type] || currentTask.task_type }}</el-descriptions-item>
        <el-descriptions-item label="任务名称" :span="2">{{ currentTask.task_name }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusTagType(currentTask.task_status)" size="small">
            {{ statusMap[currentTask.task_status] || '未知' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="模型">{{ currentTask.model_code }}</el-descriptions-item>
        <el-descriptions-item label="Token消耗">{{ currentTask.tokens_used }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ currentTask.latency_ms ? currentTask.latency_ms + 'ms' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间" :span="2">{{ currentTask.created_at }}</el-descriptions-item>
        <el-descriptions-item v-if="currentTask.result_summary" label="结果摘要" :span="2">
          {{ currentTask.result_summary }}
        </el-descriptions-item>
        <el-descriptions-item v-if="currentTask.error_message" label="错误信息" :span="2">
          <el-text type="danger">{{ currentTask.error_message }}</el-text>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getAITask } from '@/api/ai'
import request from '@/api/request'

const typeMap = {
  voucher_scan: '凭证扫描',
  risk_identify: '风险识别',
  sampling: '智能抽样',
  workpaper_gen: '底稿生成',
  compliance_check: '合规检查',
  anomaly_detect: '异常检测',
  confirm_risk: '函证风控',
  wp_review: '底稿复核',
}
const statusMap = { 0: '待执行', 1: '执行中', 2: '已完成', 3: '失败', 4: '已取消' }
const statusTagType = (s) => ({ 0: 'info', 1: 'primary', 2: 'success', 3: 'danger', 4: 'info' }[s] || '')

const loading = ref(false)
const taskList = ref([])
const filters = reactive({ task_type: '', status: '' })
const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

const detailVisible = ref(false)
const currentTask = ref(null)

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    }
    if (filters.task_type) params.task_type = filters.task_type
    if (filters.status !== '' && filters.status !== null) params.status = filters.status

    const res = await request.get('/ai/tasks', { params })
    if (res && res.data) {
      taskList.value = res.data.items || res.data || []
      pagination.total = res.total || 0
    }
  } catch (e) {
    console.error('加载AI任务列表失败:', e)
    ElMessage.error('加载任务列表失败')
  } finally {
    loading.value = false
  }
}

async function handleView(row) {
  try {
    const res = await getAITask(row.id)
    if (res && res.data) {
      currentTask.value = res.data
      detailVisible.value = true
    }
  } catch {
    currentTask.value = row
    detailVisible.value = true
  }
}

onMounted(fetchList)
</script>

<style scoped>
.ai-tasks { min-height: 100%; }
.page-header { margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.list-card :deep(.el-card__body) { padding: 0; }
.filter-bar { display: flex; gap: 8px; padding: 12px 16px; border-bottom: 1px solid #ebeef5; }
.pagination-bar { padding: 12px 16px; display: flex; justify-content: flex-end; }
</style>
