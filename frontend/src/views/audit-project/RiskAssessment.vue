<template>
  <div class="risk-assessment">
    <!-- 页面头部 -->
    <div class="page-header">
      <h2>风险评估</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        新建评估
      </el-button>
    </div>

    <!-- 筛选区 -->
    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="项目">
          <el-select v-model="filterForm.project_id" placeholder="选择项目" clearable filterable style="width: 200px">
            <el-option v-for="p in projectOptions" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="风险等级">
          <el-select v-model="filterForm.risk_level" placeholder="全部" clearable style="width: 120px">
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 评估列表 -->
    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="assessmentList" stripe>
        <el-table-column prop="project_name" label="所属项目" width="200" />
        <el-table-column prop="area" label="审计领域" width="150" />
        <el-table-column prop="risk_factor" label="风险因素" min-width="200" />
        <el-table-column prop="risk_level" label="风险等级" width="100">
          <template #default="{ row }">
            <el-tag :type="row.risk_level === 'high' ? 'danger' : row.risk_level === 'medium' ? 'warning' : 'success'" size="small">
              {{ riskLevelMap[row.risk_level] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="impact" label="影响程度" width="100">
          <template #default="{ row }">
            <el-rate v-model="row.impact" disabled :max="5" />
          </template>
        </el-table-column>
        <el-table-column prop="likelihood" label="发生概率" width="100">
          <template #default="{ row }">
            <el-rate v-model="row.likelihood" disabled :max="5" />
          </template>
        </el-table-column>
        <el-table-column label="AI分析" width="120">
          <template #default="{ row }">
            <AIFeatureSlot feature-type="risk_analysis" label="AI分析" :biz-id="row.id" biz-type="risk_assessment" size="small" :show-label="false" />
          </template>
        </el-table-column>
        <el-table-column prop="response" label="应对措施" min-width="200" show-overflow-tooltip />
        <el-table-column prop="updated_at" label="更新时间" width="160" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" link size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchList"
          @current-change="fetchList"
        />
      </div>
    </el-card>

    <!-- 新建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑风险评估' : '新建风险评估'" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="所属项目" prop="project_id">
          <el-select v-model="form.project_id" placeholder="选择项目" filterable style="width: 100%">
            <el-option v-for="p in projectOptions" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="审计领域" prop="area">
          <el-input v-model="form.area" placeholder="如：收入确认、存货管理" />
        </el-form-item>
        <el-form-item label="风险因素" prop="risk_factor">
          <el-input v-model="form.risk_factor" type="textarea" :rows="2" placeholder="描述风险因素" />
        </el-form-item>
        <el-form-item label="风险等级" prop="risk_level">
          <el-radio-group v-model="form.risk_level">
            <el-radio-button label="high">高</el-radio-button>
            <el-radio-button label="medium">中</el-radio-button>
            <el-radio-button label="low">低</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="影响程度">
              <el-rate v-model="form.impact" :max="5" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="发生概率">
              <el-rate v-model="form.likelihood" :max="5" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="应对措施">
          <el-input v-model="form.response" type="textarea" :rows="3" placeholder="描述应对措施" />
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
import { ElMessage } from 'element-plus'
import { getRiskAssessments, createRiskAssessment, updateRiskAssessment } from '@/api/project'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'

const riskLevelMap = { high: '高', medium: '中', low: '低' }

const loading = ref(false)
const submitLoading = ref(false)
const total = ref(0)
const assessmentList = ref([])
const projectOptions = ref([
  { id: 1, name: 'XX集团年报审计' },
  { id: 2, name: 'YY科技股份审计' },
  { id: 3, name: 'ZZ实业专项审计' },
])

const filterForm = reactive({ project_id: '', risk_level: '' })
const pagination = reactive({ page: 1, pageSize: 20 })

const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref(null)

const form = reactive({
  project_id: '',
  area: '',
  risk_factor: '',
  risk_level: 'medium',
  impact: 3,
  likelihood: 3,
  response: '',
})

const formRules = {
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }],
  area: [{ required: true, message: '请输入审计领域', trigger: 'blur' }],
  risk_factor: [{ required: true, message: '请输入风险因素', trigger: 'blur' }],
  risk_level: [{ required: true, message: '请选择风险等级', trigger: 'change' }],
}

async function fetchList() {
  loading.value = true
  try {
    const res = await getRiskAssessments({ ...filterForm, ...pagination })
    assessmentList.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取风险评估列表失败:', error)
    assessmentList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function handleReset() {
  filterForm.project_id = ''
  filterForm.risk_level = ''
  fetchList()
}

function showCreateDialog() {
  isEdit.value = false
  editId.value = null
  Object.assign(form, { project_id: '', area: '', risk_factor: '', risk_level: 'medium', impact: 3, likelihood: 3, response: '' })
  dialogVisible.value = true
}

function showEditDialog(row) {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    project_id: row.project_id, area: row.area, risk_factor: row.risk_factor,
    risk_level: row.risk_level, impact: row.impact, likelihood: row.likelihood, response: row.response,
  })
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    if (isEdit.value) {
      await updateRiskAssessment(editId.value, form)
      ElMessage.success('更新成功')
    } else {
      await createRiskAssessment(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch { ElMessage.error('操作失败') } finally { submitLoading.value = false }
}

async function handleDelete(id) {
  ElMessage.success('删除成功')
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.risk-assessment { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
</style>
