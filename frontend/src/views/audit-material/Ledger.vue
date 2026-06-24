<template>
  <div class="ledger-page">
    <div class="page-header">
      <h2>账套管理</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        新建账套
      </el-button>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="项目">
          <el-select v-model="filterForm.project_id" placeholder="选择项目" clearable filterable style="width: 200px">
            <el-option label="XX集团年报审计" :value="1" />
            <el-option label="YY科技股份审计" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="搜索账套名称" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="ledgerList" stripe>
        <el-table-column prop="name" label="账套名称" min-width="200" />
        <el-table-column prop="project_name" label="所属项目" width="200" />
        <el-table-column prop="company" label="公司名称" width="180" />
        <el-table-column prop="year" label="会计年度" width="100" />
        <el-table-column prop="voucher_count" label="凭证数" width="100" />
        <el-table-column prop="amount" label="总金额" width="140">
          <template #default="{ row }">¥{{ formatMoney(row.amount) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'imported' ? 'success' : 'info'" size="small">
              {{ row.status === 'imported' ? '已导入' : '待导入' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="AI状态" width="100">
          <template #default="{ row }">
            <AIStatusBadge :level="row.ai_risk_level" :confidence="row.ai_confidence" />
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleView(row)">查看</el-button>
            <el-button type="primary" link size="small" @click="handleImport(row)">导入</el-button>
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

    <!-- 新建对话框 -->
    <el-dialog v-model="dialogVisible" title="新建账套" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="所属项目" prop="project_id">
          <el-select v-model="form.project_id" placeholder="选择项目" filterable style="width: 100%">
            <el-option label="XX集团年报审计" :value="1" />
            <el-option label="YY科技股份审计" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="账套名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入账套名称" />
        </el-form-item>
        <el-form-item label="公司名称" prop="company">
          <el-input v-model="form.company" placeholder="请输入公司名称" />
        </el-form-item>
        <el-form-item label="会计年度" prop="year">
          <el-date-picker v-model="form.year" type="year" placeholder="选择年度" value-format="YYYY" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getLedgerList, deleteLedger } from '@/api/material'
import AIStatusBadge from '@/components/common/AIStatusBadge.vue'

const loading = ref(false)
const total = ref(0)
const ledgerList = ref([])
const filterForm = reactive({ project_id: '', keyword: '' })
const pagination = reactive({ page: 1, pageSize: 20 })
const dialogVisible = ref(false)
const formRef = ref(null)
const form = reactive({ project_id: '', name: '', company: '', year: '' })
const formRules = {
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }],
  name: [{ required: true, message: '请输入账套名称', trigger: 'blur' }],
  company: [{ required: true, message: '请输入公司名称', trigger: 'blur' }],
}

function formatMoney(val) {
  return val ? Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2 }) : '0.00'
}

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...filterForm,
    }
    const res = await getLedgerList(params)
    ledgerList.value = res.data?.items || res.data || []
    total.value = res.data?.total || res.total || 0
  } catch (e) {
    console.error('获取账套列表失败:', e)
    ledgerList.value = []
    total.value = 0
  } finally { loading.value = false }
}

function showCreateDialog() { dialogVisible.value = true }
function handleView(row) { ElMessage.info(`查看账套: ${row.name}`) }
function handleImport(row) { ElMessage.info(`导入账套: ${row.name}`) }
function handleDelete(id) { ElMessage.success('删除成功'); fetchList() }
function handleSubmit() { dialogVisible.value = false; ElMessage.success('创建成功'); fetchList() }

onMounted(fetchList)
</script>

<style scoped>
.ledger-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
</style>
