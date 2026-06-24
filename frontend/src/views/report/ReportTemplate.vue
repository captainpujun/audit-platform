<template>
  <div class="report-template-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <h2>报告模板管理</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>新建模板
      </el-button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="filters.type" placeholder="模板类型" clearable @change="fetchTemplates">
        <el-option v-for="(label, value) in typeLabels" :key="value" :label="label" :value="value" />
      </el-select>
    </div>

    <!-- 模板列表 -->
    <el-table :data="templates" v-loading="loading" stripe>
      <el-table-column prop="name" label="模板名称" min-width="180" />
      <el-table-column prop="type" label="模板类型" width="150">
        <template #default="{ row }">
          <el-tag size="small">{{ typeLabels[row.type] || row.type }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
      <el-table-column prop="is_builtin" label="内置" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_builtin === 1 ? 'success' : 'info'" size="small">
            {{ row.is_builtin === 1 ? '是' : '否' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="170">
        <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="250" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="handlePreview(row)">预览</el-button>
          <el-button size="small" type="primary" @click="showEditDialog(row)">编辑</el-button>
          <el-button
            size="small"
            type="danger"
            :disabled="row.is_builtin === 1"
            @click="handleDelete(row)"
          >删除</el-button>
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
        @current-change="fetchTemplates"
        @size-change="fetchTemplates"
      />
    </div>

    <!-- 创建/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑模板' : '新建模板'"
      width="800px"
      destroy-on-close
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="模板名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入模板名称" />
        </el-form-item>
        <el-form-item label="模板类型" prop="type">
          <el-select v-model="form.type" placeholder="请选择模板类型">
            <el-option v-for="(label, value) in typeLabels" :key="value" :label="label" :value="value" />
          </el-select>
        </el-form-item>
        <el-form-item label="模板描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入模板描述" />
        </el-form-item>
        <el-form-item label="HTML模板" prop="content_template">
          <el-input
            v-model="form.content_template"
            type="textarea"
            :rows="12"
            placeholder="请输入HTML模板内容，使用 {{变量名}} 作为占位符"
            style="font-family: monospace;"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" :active-value="1" :inactive-value="0" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ isEdit ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 预览弹窗 -->
    <el-dialog v-model="previewVisible" title="模板预览" width="900px">
      <div class="preview-header">
        <span><strong>模板:</strong> {{ previewData.template_name }}</span>
      </div>
      <div class="preview-variables" v-if="previewData.variables && Object.keys(previewData.variables).length > 0">
        <h4>可用变量:</h4>
        <el-tag
          v-for="(desc, name) in previewData.variables"
          :key="name"
          size="small"
          class="variable-tag"
        >{{ formatVar(name, desc) }}</el-tag>
      </div>
      <div class="preview-content" v-html="previewData.preview_html"></div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getReportTemplates,
  createReportTemplate,
  updateReportTemplate,
  deleteReportTemplate,
  previewTemplate,
} from '@/api/report'

const loading = ref(false)
const submitting = ref(false)
const templates = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)

const filters = reactive({ type: '' })

const typeLabels = {
  inventory_monthly: '库存月度分析',
  audit_finding: '审计发现',
  risk_assessment: '风险评估',
  custom: '自定义',
}

const formatVar = (name, desc) => `{{${name}}} - ${desc}`

// 表单
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref(null)
const form = reactive({
  name: '',
  type: 'custom',
  content_template: '',
  description: '',
  status: 1,
})

const rules = {
  name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择模板类型', trigger: 'change' }],
  content_template: [{ required: true, message: '请输入HTML模板内容', trigger: 'blur' }],
}

// 预览
const previewVisible = ref(false)
const previewData = ref({})

const formatTime = (t) => t ? new Date(t).toLocaleString('zh-CN') : '-'

const fetchTemplates = async () => {
  loading.value = true
  try {
    const res = await getReportTemplates({
      firm_id: 1,
      page: page.value,
      page_size: pageSize.value,
      type: filters.type || undefined,
    })
    templates.value = res.data?.data || []
    total.value = res.data?.total || 0
  } catch (e) {
    console.error('获取模板列表失败', e)
  } finally {
    loading.value = false
  }
}

const showCreateDialog = () => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, { name: '', type: 'custom', content_template: '', description: '', status: 1 })
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    type: row.type,
    content_template: row.content_template,
    description: row.description || '',
    status: row.status,
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
  } catch {
    return
  }
  submitting.value = true
  try {
    if (isEdit.value) {
      await updateReportTemplate(editId.value, form)
      ElMessage.success('模板更新成功')
    } else {
      await createReportTemplate({ ...form, firm_id: 1 })
      ElMessage.success('模板创建成功')
    }
    dialogVisible.value = false
    fetchTemplates()
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除模板「${row.name}」？`, '删除确认', { type: 'warning' })
    await deleteReportTemplate(row.id)
    ElMessage.success('模板删除成功')
    fetchTemplates()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.response?.data?.message || '删除失败')
  }
}

const handlePreview = async (row) => {
  try {
    const res = await previewTemplate(row.id)
    previewData.value = res.data || {}
    previewVisible.value = true
  } catch (e) {
    ElMessage.error('预览失败')
  }
}

onMounted(fetchTemplates)
</script>

<style scoped>
.report-template-page {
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
.filter-bar {
  margin-bottom: 16px;
}
.pagination-bar {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
.preview-header {
  margin-bottom: 12px;
}
.preview-variables {
  margin-bottom: 16px;
}
.preview-variables h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
}
.variable-tag {
  margin: 0 8px 8px 0;
}
.preview-content {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 16px;
  max-height: 500px;
  overflow-y: auto;
  background: #fff;
}
</style>
