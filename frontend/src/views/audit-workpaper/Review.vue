<template>
  <div class="review-page">
    <div class="page-header">
      <h2>底稿复核</h2>
      <div class="header-stats">
        <el-statistic title="待复核" :value="stats.pending" />
        <el-statistic title="本周已复核" :value="stats.reviewed" />
        <el-statistic title="退回" :value="stats.rejected" />
      </div>
    </div>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="reviewList" stripe>
        <el-table-column prop="name" label="底稿名称" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click="handleReview(row)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="project_name" label="所属项目" width="180" />
        <el-table-column prop="type" label="类型" width="120" />
        <el-table-column prop="author" label="编制人" width="100" />
        <el-table-column prop="submitted_at" label="提交时间" width="160" />
        <el-table-column label="AI复核" width="120">
          <template #default="{ row }">
            <AIFeatureSlot feature-type="workpaper_review" label="AI复核" :biz-id="row.id" biz-type="workpaper" size="small" :show-label="false" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleReview(row)">复核</el-button>
            <el-button type="success" link size="small" @click="handleApprove(row)">通过</el-button>
            <el-button type="danger" link size="small" @click="handleReject(row)">退回</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 复核对话框 -->
    <el-dialog v-model="reviewDialogVisible" title="底稿复核" width="700px">
      <div class="review-content">
        <h3>{{ currentWorkpaper.name }}</h3>
        <el-descriptions :column="2" border size="small" style="margin: 16px 0">
          <el-descriptions-item label="编制人">{{ currentWorkpaper.author }}</el-descriptions-item>
          <el-descriptions-item label="提交时间">{{ currentWorkpaper.submitted_at }}</el-descriptions-item>
        </el-descriptions>
        <el-input v-model="reviewComment" type="textarea" :rows="4" placeholder="请输入复核意见..." />
      </div>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmReject">退回修改</el-button>
        <el-button type="success" @click="confirmApprove">复核通过</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'
import { getReviewList, approveReview, rejectReview } from '@/api/workpaper'

const loading = ref(false)
const stats = reactive({ pending: 3, reviewed: 12, rejected: 2 })
const reviewList = ref([])
const reviewDialogVisible = ref(false)
const currentWorkpaper = ref({})
const reviewComment = ref('')

async function fetchList() {
  loading.value = true
  try {
    const res = await getReviewList({ status: 'pending' })
    reviewList.value = res.data?.items || res.data || []
  } catch (e) {
    console.error('获取复核列表失败:', e)
    reviewList.value = []
  } finally { loading.value = false }
}

function handleReview(row) {
  currentWorkpaper.value = row
  reviewComment.value = ''
  reviewDialogVisible.value = true
}

async function handleApprove(row) {
  try {
    await approveReview(row.id)
    ElMessage.success(`${row.name} 复核通过`)
    fetchList()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
}

function handleReject(row) {
  currentWorkpaper.value = row
  reviewComment.value = ''
  reviewDialogVisible.value = true
}

async function confirmApprove() {
  reviewDialogVisible.value = false
  try {
    await approveReview(currentWorkpaper.value.id)
    ElMessage.success(`${currentWorkpaper.value.name} 复核通过`)
    fetchList()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
}

async function confirmReject() {
  if (!reviewComment.value.trim()) { ElMessage.warning('请输入退回原因'); return }
  reviewDialogVisible.value = false
  try {
    await rejectReview(currentWorkpaper.value.id, { reason: reviewComment.value })
    ElMessage.warning(`${currentWorkpaper.value.name} 已退回`)
    fetchList()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.review-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.header-stats { display: flex; gap: 32px; }
.list-card :deep(.el-card__body) { padding: 0; }
.review-content h3 { margin-bottom: 12px; }
</style>
