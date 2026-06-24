<template>
  <div class="project-list">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-left">
        <h2>审计项目</h2>
        <span class="project-count">共 {{ total }} 个项目</span>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>
          新建项目
        </el-button>
      </div>
    </div>

    <!-- 搜索筛选区 -->
    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="项目名称">
          <el-input
            v-model="filterForm.keyword"
            placeholder="搜索项目名称/编号"
            clearable
            prefix-icon="Search"
            style="width: 240px"
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="项目状态">
          <el-select v-model="filterForm.status" placeholder="全部状态" clearable style="width: 140px">
            <el-option label="未开始" value="not_started" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
        <el-form-item label="审计类型">
          <el-select v-model="filterForm.audit_type" placeholder="全部类型" clearable style="width: 140px">
            <el-option label="年报审计" value="annual" />
            <el-option label="专项审计" value="special" />
            <el-option label="IPO审计" value="ipo" />
            <el-option label="内控审计" value="internal" />
            <el-option label="清算审计" value="liquidation" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 项目列表 -->
    <el-card shadow="never" class="list-card">
      <el-table
        v-loading="loading"
        :data="projectList"
        stripe
        highlight-current-row
        @row-click="handleRowClick"
      >
        <el-table-column prop="code" label="项目编号" width="120" />
        <el-table-column prop="name" label="项目名称" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click.stop="goToDetail(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="client_name" label="被审计单位" width="180" />
        <el-table-column prop="audit_type" label="审计类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ auditTypeMap[row.audit_type] || row.audit_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">
              {{ statusMap[row.status] || row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="partner_name" label="项目合伙人" width="120" />
        <el-table-column prop="manager_name" label="项目经理" width="120" />
        <el-table-column prop="start_date" label="开始日期" width="110" />
        <el-table-column prop="end_date" label="截止日期" width="110" />
        <el-table-column prop="progress" label="进度" width="120">
          <template #default="{ row }">
            <el-progress :percentage="row.progress || 0" :stroke-width="6" />
          </template>
        </el-table-column>
        <el-table-column label="AI风险" width="100">
          <template #default="{ row }">
            <AIStatusBadge :level="row.ai_risk_level" :confidence="row.ai_confidence" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click.stop="goToDetail(row.id)">
              详情
            </el-button>
            <el-button type="primary" link size="small" @click.stop="showEditDialog(row)">
              编辑
            </el-button>
            <el-popconfirm title="确定删除该项目？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" link size="small" @click.stop>删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 新建/编辑项目对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑项目' : '新建项目'"
      width="680px"
      destroy-on-close
    >
      <el-form ref="projectFormRef" :model="projectForm" :rules="projectRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="项目名称" prop="name">
              <el-input v-model="projectForm.name" placeholder="请输入项目名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目编号" prop="code">
              <el-input v-model="projectForm.code" placeholder="自动生成" :disabled="isEdit" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="被审计单位" prop="client_name">
              <el-input v-model="projectForm.client_name" placeholder="请输入被审计单位" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="审计类型" prop="audit_type">
              <el-select v-model="projectForm.audit_type" placeholder="请选择" style="width: 100%">
                <el-option label="年报审计" value="annual" />
                <el-option label="专项审计" value="special" />
                <el-option label="IPO审计" value="ipo" />
                <el-option label="内控审计" value="internal" />
                <el-option label="清算审计" value="liquidation" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="项目合伙人" prop="partner_id">
              <el-select v-model="projectForm.partner_id" placeholder="请选择" filterable style="width: 100%">
                <el-option v-for="p in partnerList" :key="p.id" :label="p.name" :value="p.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目经理" prop="manager_id">
              <el-select v-model="projectForm.manager_id" placeholder="请选择" filterable style="width: 100%">
                <el-option v-for="m in managerList" :key="m.id" :label="m.name" :value="m.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开始日期" prop="start_date">
              <el-date-picker v-model="projectForm.start_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="截止日期" prop="end_date">
              <el-date-picker v-model="projectForm.end_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="projectForm.remark" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getProjectList, createProject, updateProject, deleteProject } from '@/api/project'
import AIStatusBadge from '@/components/common/AIStatusBadge.vue'

const router = useRouter()

// 状态映射
const statusMap = {
  not_started: '未开始',
  in_progress: '进行中',
  completed: '已完成',
  archived: '已归档',
}

const auditTypeMap = {
  annual: '年报审计',
  special: '专项审计',
  ipo: 'IPO审计',
  internal: '内控审计',
  liquidation: '清算审计',
}

// 加载状态
const loading = ref(false)
const submitLoading = ref(false)
const total = ref(0)
const projectList = ref([])
const partnerList = ref([])
const managerList = ref([])

// 筛选表单
const filterForm = reactive({
  keyword: '',
  status: '',
  audit_type: '',
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
})

// 对话框
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const projectFormRef = ref(null)

const projectForm = reactive({
  name: '',
  code: '',
  client_name: '',
  audit_type: '',
  partner_id: '',
  manager_id: '',
  start_date: '',
  end_date: '',
  remark: '',
})

const projectRules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  client_name: [{ required: true, message: '请输入被审计单位', trigger: 'blur' }],
  audit_type: [{ required: true, message: '请选择审计类型', trigger: 'change' }],
}

// 获取列表
async function fetchList() {
  loading.value = true
  try {
    const params = {
      ...filterForm,
      page: pagination.page,
      page_size: pagination.pageSize,
    }
    const res = await getProjectList(params)
    projectList.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取项目列表失败:', error)
    projectList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

// 搜索
function handleSearch() {
  pagination.page = 1
  fetchList()
}

// 重置
function handleReset() {
  filterForm.keyword = ''
  filterForm.status = ''
  filterForm.audit_type = ''
  handleSearch()
}

// 状态标签类型
function statusTagType(status) {
  const map = {
    not_started: 'info',
    in_progress: 'primary',
    completed: 'success',
    archived: 'info',
  }
  return map[status] || ''
}

// 行点击
function handleRowClick(row) {
  goToDetail(row.id)
}

// 跳转详情
function goToDetail(id) {
  router.push(`/audit-project/detail/${id}`)
}

// 新建对话框
function showCreateDialog() {
  isEdit.value = false
  editId.value = null
  Object.assign(projectForm, {
    name: '', code: '', client_name: '', audit_type: '',
    partner_id: '', manager_id: '', start_date: '', end_date: '', remark: '',
  })
  dialogVisible.value = true
}

// 编辑对话框
function showEditDialog(row) {
  isEdit.value = true
  editId.value = row.id
  Object.assign(projectForm, {
    name: row.name,
    code: row.code,
    client_name: row.client_name,
    audit_type: row.audit_type,
    partner_id: row.partner_id,
    manager_id: row.manager_id,
    start_date: row.start_date,
    end_date: row.end_date,
    remark: row.remark,
  })
  dialogVisible.value = true
}

// 提交表单
async function handleSubmit() {
  const valid = await projectFormRef.value?.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    if (isEdit.value) {
      await updateProject(editId.value, projectForm)
      ElMessage.success('更新成功')
    } else {
      await createProject(projectForm)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (error) {
    ElMessage.error(error?.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

// 删除
async function handleDelete(id) {
  try {
    await deleteProject(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (error) {
    ElMessage.error(error?.message || '删除失败')
  }
}

// 分页
function handleSizeChange() {
  pagination.page = 1
  fetchList()
}

function handlePageChange() {
  fetchList()
}

onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.project-list {
  min-height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.header-left h2 {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.project-count {
  font-size: 13px;
  color: #909399;
}

.filter-card {
  margin-bottom: 16px;
}

.filter-card :deep(.el-card__body) {
  padding-bottom: 2px;
}

.list-card :deep(.el-card__body) {
  padding: 0;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  padding: 16px 20px;
}
</style>
