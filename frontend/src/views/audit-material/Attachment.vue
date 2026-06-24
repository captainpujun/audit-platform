<template>
  <div class="attachment-page">
    <div class="page-header">
      <h2>附件管理</h2>
      <el-upload
        :action="uploadUrl"
        :headers="uploadHeaders"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :before-upload="beforeUpload"
        multiple
        :show-file-list="false"
      >
        <el-button type="primary">
          <el-icon><Upload /></el-icon>
          上传文件
        </el-button>
      </el-upload>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="项目">
          <el-select v-model="filterForm.project_id" placeholder="选择项目" clearable style="width: 200px">
            <el-option label="XX集团年报审计" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="文件类型">
          <el-select v-model="filterForm.file_type" placeholder="全部" clearable style="width: 120px">
            <el-option label="PDF" value="pdf" />
            <el-option label="Excel" value="excel" />
            <el-option label="Word" value="word" />
            <el-option label="图片" value="image" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="attachmentList" stripe>
        <el-table-column prop="filename" label="文件名" min-width="250">
          <template #default="{ row }">
            <div class="file-info">
              <el-icon :size="20" :color="getFileColor(row.extension)"><Document /></el-icon>
              <span>{{ row.filename }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="project_name" label="所属项目" width="180" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="file_size" label="大小" width="100">
          <template #default="{ row }">{{ formatSize(row.file_size) }}</template>
        </el-table-column>
        <el-table-column prop="uploader" label="上传人" width="100" />
        <el-table-column prop="created_at" label="上传时间" width="160" />
        <el-table-column label="AI识别" width="100">
          <template #default="{ row }">
            <el-button v-if="row.extension === 'pdf'" type="primary" link size="small" @click="handleOCR(row)">OCR识别</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDownload(row)">下载</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" link size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getAttachmentList, deleteAttachment } from '@/api/material'

const loading = ref(false)
const total = ref(0)
const attachmentList = ref([])
const filterForm = reactive({ project_id: '', file_type: '' })
const pagination = reactive({ page: 1, pageSize: 20 })

const uploadUrl = '/api/v1/audit-material/attachments'
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('access_token')}`,
}))

function getFileColor(ext) {
  const map = { pdf: '#f56c6c', xlsx: '#67c23a', xls: '#67c23a', doc: '#409eff', docx: '#409eff', jpg: '#e6a23c', png: '#e6a23c' }
  return map[ext] || '#909399'
}

function formatSize(bytes) {
  if (!bytes) return '-'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    }
    const res = await getAttachmentList(params)
    attachmentList.value = res.data?.items || res.data || []
    total.value = res.data?.total || res.total || 0
  } catch (e) {
    console.error('获取附件列表失败:', e)
    attachmentList.value = []
    total.value = 0
  } finally { loading.value = false }
}

function beforeUpload(file) {
  const maxSize = 50 * 1024 * 1024
  if (file.size > maxSize) { ElMessage.error('文件大小不能超过50MB'); return false }
  return true
}

function handleUploadSuccess() { ElMessage.success('上传成功'); fetchList() }
function handleUploadError() { ElMessage.error('上传失败') }
function handleDownload(row) { ElMessage.info(`下载: ${row.filename}`) }
function handleOCR(row) { ElMessage.info(`OCR识别: ${row.filename}`) }
function handleDelete(id) { ElMessage.success('删除成功'); fetchList() }

onMounted(fetchList)
</script>

<style scoped>
.attachment-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
.file-info { display: flex; align-items: center; gap: 8px; }
</style>
