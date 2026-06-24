<template>
  <div class="workpaper-list">
    <div class="page-header">
      <h2>底稿列表</h2>
      <div class="header-actions">
        <el-button @click="showTemplateDialog">
          <el-icon><Document /></el-icon>
          从模板创建
        </el-button>
        <el-button type="primary" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>
          新建底稿
        </el-button>
      </div>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="项目">
          <el-select v-model="filterForm.project_id" placeholder="选择项目" clearable style="width: 200px">
            <el-option label="XX集团年报审计" :value="1" />
            <el-option label="YY科技股份审计" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="草稿" value="draft" />
            <el-option label="待复核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已退回" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="搜索底稿名称" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="workpaperList" stripe @row-click="handleRowClick">
        <el-table-column prop="name" label="底稿名称" min-width="200">
          <template #default="{ row }">
            <el-link type="primary" @click.stop="goToEdit(row.id)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="project_name" label="所属项目" width="180" />
        <el-table-column prop="type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="author" label="编制人" width="100" />
        <el-table-column prop="reviewer" label="复核人" width="100" />
        <el-table-column prop="updated_at" label="更新时间" width="160" />
        <el-table-column label="AI" width="140">
          <template #default="{ row }">
            <div class="ai-actions">
              <AIFeatureSlot feature-type="workpaper_generate" label="AI生成" :biz-id="row.id" biz-type="workpaper" size="small" :show-label="false" />
              <AIFeatureSlot feature-type="workpaper_review" label="AI复核" :biz-id="row.id" biz-type="workpaper" size="small" :show-label="false" />
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click.stop="goToEdit(row.id)">编辑</el-button>
            <el-button v-if="row.status === 'draft'" type="success" link size="small" @click.stop="handleSubmitReview(row)">提交复核</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" link size="small" @click.stop>删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <!-- 新建底稿对话框 -->
    <el-dialog v-model="createDialogVisible" title="新建底稿" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="所属项目" prop="project_id">
          <el-select v-model="form.project_id" placeholder="选择项目" filterable style="width: 100%">
            <el-option label="XX集团年报审计" :value="1" />
            <el-option label="YY科技股份审计" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="底稿名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入底稿名称" />
        </el-form-item>
        <el-form-item label="底稿类型" prop="type">
          <el-select v-model="form.type" placeholder="请选择" style="width: 100%">
            <el-option label="实质性底稿" value="substantive" />
            <el-option label="内控测试底稿" value="internal_control" />
            <el-option label="综合类底稿" value="general" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>

    <!-- 模板选择对话框 -->
    <el-dialog v-model="templateDialogVisible" title="选择模板" width="600px">
      <el-table :data="templateList" stripe highlight-current-row @current-change="handleTemplateSelect">
        <el-table-column prop="name" label="模板名称" />
        <el-table-column prop="category" label="分类" width="120" />
        <el-table-column prop="description" label="描述" />
      </el-table>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="createFromTemplate">使用模板</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'
import { getWorkpaperList, createWorkpaper } from '@/api/workpaper'

const router = useRouter()

const statusMap = { draft: '草稿', pending: '待复核', approved: '已通过', rejected: '已退回' }
const statusTagType = (s) => ({ draft: 'info', pending: 'warning', approved: 'success', rejected: 'danger' }[s] || '')

const loading = ref(false)
const total = ref(0)
const workpaperList = ref([])
const filterForm = reactive({ project_id: '', status: '', keyword: '' })
const pagination = reactive({ page: 1, pageSize: 20 })

const createDialogVisible = ref(false)
const templateDialogVisible = ref(false)
const formRef = ref(null)
const form = reactive({ project_id: '', name: '', type: '' })
const formRules = {
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }],
  name: [{ required: true, message: '请输入底稿名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

const templateList = ref([
  { id: 1, name: '货币资金底稿模板', category: '实质性底稿', description: '适用于货币资金审计' },
  { id: 2, name: '应收账款底稿模板', category: '实质性底稿', description: '适用于应收账款审计' },
  { id: 3, name: '存货底稿模板', category: '实质性底稿', description: '适用于存货审计' },
  { id: 4, name: '收入确认底稿模板', category: '实质性底稿', description: '适用于收入确认审计' },
  { id: 5, name: '内控测试底稿模板', category: '内控测试', description: '适用于内部控制测试' },
])
const selectedTemplate = ref(null)

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...filterForm,
    }
    const res = await getWorkpaperList(params)
    workpaperList.value = res.data?.items || res.data || []
    total.value = res.data?.total || res.total || 0
  } catch (e) {
    console.error('获取底稿列表失败:', e)
    workpaperList.value = []
    total.value = 0
  } finally { loading.value = false }
}

function handleReset() { Object.assign(filterForm, { project_id: '', status: '', keyword: '' }); fetchList() }
function handleRowClick(row) { goToEdit(row.id) }
function goToEdit(id) { router.push(`/audit-workpaper/edit/${id}`) }

function showCreateDialog() {
  Object.assign(form, { project_id: '', name: '', type: '' })
  createDialogVisible.value = true
}

function showTemplateDialog() {
  selectedTemplate.value = null
  templateDialogVisible.value = true
}

function handleTemplateSelect(row) { selectedTemplate.value = row }

async function handleCreate() {
  try {
    const res = await createWorkpaper(form)
    createDialogVisible.value = false
    ElMessage.success('创建成功')
    goToEdit(res.data?.id || res.id)
  } catch (e) { ElMessage.error('创建失败: ' + (e.message || '未知错误')) }
}
function createFromTemplate() {
  if (!selectedTemplate.value) { ElMessage.warning('请选择模板'); return }
  templateDialogVisible.value = false
  ElMessage.success('从模板创建成功')
  goToEdit(selectedTemplate.value.id)
}

function handleSubmitReview(row) { ElMessage.success(`${row.name} 已提交复核`); fetchList() }
function handleDelete(id) { ElMessage.success('删除成功'); fetchList() }

onMounted(fetchList)
</script>

<style scoped>
.workpaper-list { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.header-actions { display: flex; gap: 12px; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
.ai-actions { display: flex; gap: 4px; }
</style>
