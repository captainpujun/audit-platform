<template>
  <div class="log-page">
    <div class="page-header">
      <h2>操作日志</h2>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="操作人">
          <el-input v-model="filterForm.operator" placeholder="用户名" clearable style="width: 140px" />
        </el-form-item>
        <el-form-item label="操作类型">
          <el-select v-model="filterForm.op_type" placeholder="全部" clearable style="width: 120px">
            <el-option label="登录" value="login" />
            <el-option label="创建" value="create" />
            <el-option label="修改" value="update" />
            <el-option label="删除" value="delete" />
            <el-option label="导出" value="export" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="filterForm.date_range"
            type="daterange"
            start-placeholder="开始"
            end-placeholder="结束"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="logList" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="operator" label="操作人" width="100" />
        <el-table-column prop="op_type" label="操作类型" width="100">
          <template #default="{ row }">
            <el-tag :type="typeTagType(row.op_type)" size="small">{{ typeMap[row.op_type] || row.op_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="module" label="模块" width="120" />
        <el-table-column prop="description" label="操作描述" min-width="250" show-overflow-tooltip />
        <el-table-column prop="ip_address" label="IP地址" width="140" />
        <el-table-column prop="created_at" label="操作时间" width="180" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @current-change="fetchList"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>

    <!-- 日志详情对话框 -->
    <el-dialog v-model="detailVisible" title="日志详情" width="560px" destroy-on-close>
      <el-descriptions :column="1" border size="small">
        <el-descriptions-item label="ID">{{ detailData.id }}</el-descriptions-item>
        <el-descriptions-item label="操作人">{{ detailData.operator }}</el-descriptions-item>
        <el-descriptions-item label="操作类型">{{ typeMap[detailData.op_type] || detailData.op_type }}</el-descriptions-item>
        <el-descriptions-item label="模块">{{ detailData.module }}</el-descriptions-item>
        <el-descriptions-item label="操作描述">{{ detailData.description }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ detailData.ip_address || '-' }}</el-descriptions-item>
        <el-descriptions-item label="请求方法">{{ detailData.request_method || '-' }}</el-descriptions-item>
        <el-descriptions-item label="请求URL">{{ detailData.request_url || '-' }}</el-descriptions-item>
        <el-descriptions-item label="响应状态码">{{ detailData.response_code || '-' }}</el-descriptions-item>
        <el-descriptions-item label="操作时间">{{ detailData.created_at }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getOperationLogList, getOperationLogDetail } from '@/api/system'

const typeMap = { login: '登录', create: '创建', update: '修改', delete: '删除', export: '导出' }
const typeTagType = (t) => ({ login: 'info', create: 'success', update: 'warning', delete: 'danger', export: '' }[t] || 'info')

const loading = ref(false)
const total = ref(0)
const logList = ref([])
const filterForm = reactive({ operator: '', op_type: '', date_range: null })
const pagination = reactive({ page: 1, pageSize: 20 })

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    }
    if (filterForm.operator) params.operator = filterForm.operator
    if (filterForm.op_type) params.op_type = filterForm.op_type
    if (filterForm.date_range && filterForm.date_range.length === 2) {
      params.date_start = filterForm.date_range[0]
      params.date_end = filterForm.date_range[1]
    }
    const res = await getOperationLogList(params)
    logList.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    console.error('获取操作日志失败:', e)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.page = 1
  fetchList()
}

function handleReset() {
  Object.assign(filterForm, { operator: '', op_type: '', date_range: null })
  pagination.page = 1
  fetchList()
}

function handleSizeChange() {
  pagination.page = 1
  fetchList()
}

// 日志详情
const detailVisible = ref(false)
const detailData = ref({})

async function handleDetail(row) {
  try {
    const res = await getOperationLogDetail(row.id)
    detailData.value = res.data || row
  } catch {
    detailData.value = row
  }
  detailVisible.value = true
}

onMounted(fetchList)
</script>

<style scoped>
.log-page { min-height: 100%; }
.page-header { margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
</style>
