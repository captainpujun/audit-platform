<template>
  <div class="tracking-page">
    <div class="page-header">
      <h2>整改跟踪</h2>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="待整改" :value="stats.open" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="整改中" :value="stats.in_progress" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="已完成" :value="stats.resolved" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="整改率" :value="stats.rate" suffix="%" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 整改跟踪列表 -->
    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="trackingList" stripe>
        <el-table-column prop="code" label="编号" width="120" />
        <el-table-column prop="misstatement" label="错报事项" min-width="200" show-overflow-tooltip />
        <el-table-column prop="responsible" label="责任人" width="100" />
        <el-table-column prop="deadline" label="整改期限" width="110" />
        <el-table-column prop="progress" label="整改进度" width="160">
          <template #default="{ row }">
            <el-progress :percentage="row.progress" :status="row.progress === 100 ? 'success' : ''" />
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="整改说明" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleUpdate(row)">更新进度</el-button>
            <el-button v-if="row.status !== 'resolved'" type="success" link size="small" @click="handleComplete(row)">标记完成</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 更新进度对话框 -->
    <el-dialog v-model="dialogVisible" title="更新整改进度" width="500px">
      <el-form label-width="100px">
        <el-form-item label="整改进度">
          <el-slider v-model="updateForm.progress" :marks="{ 0: '0%', 50: '50%', 100: '100%' }" />
        </el-form-item>
        <el-form-item label="整改说明">
          <el-input v-model="updateForm.remark" type="textarea" :rows="3" placeholder="请输入整改说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmUpdate">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getTrackingList, updateTracking, completeTracking } from '@/api/rectification'

const statusMap = { open: '未整改', in_progress: '整改中', resolved: '已整改' }
const statusTagType = (s) => ({ open: 'danger', in_progress: 'warning', resolved: 'success' }[s] || '')

const loading = ref(false)
const stats = reactive({ open: 2, in_progress: 3, resolved: 5, rate: 50 })
const trackingList = ref([])
const dialogVisible = ref(false)
const updateForm = reactive({ id: null, progress: 0, remark: '' })

async function fetchList() {
  loading.value = true
  try {
    const res = await getTrackingList()
    trackingList.value = res.data?.items || res.data || []
  } catch (e) {
    console.error('获取整改跟踪列表失败:', e)
    trackingList.value = []
  } finally { loading.value = false }
}

function handleUpdate(row) {
  updateForm.id = row.id
  updateForm.progress = row.progress
  updateForm.remark = row.remark
  dialogVisible.value = true
}

async function confirmUpdate() {
  try {
    await updateTracking(updateForm.id, { progress: updateForm.progress, remark: updateForm.remark })
    dialogVisible.value = false
    ElMessage.success('进度已更新')
    fetchList()
  } catch (e) { ElMessage.error('更新失败: ' + (e.message || '未知错误')) }
}

async function handleComplete(row) {
  try {
    await completeTracking(row.id)
    row.progress = 100
    row.status = 'resolved'
    ElMessage.success(`${row.code} 已标记为完成`)
    fetchList()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
}

onMounted(fetchList)
</script>

<style scoped>
.tracking-page { min-height: 100%; }
.page-header { margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.stat-cards { margin-bottom: 20px; }
.list-card :deep(.el-card__body) { padding: 0; }
</style>
