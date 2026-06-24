<template>
  <div class="data-import-page">
    <div class="page-header">
      <h2>数据导入</h2>
      <p class="page-desc">支持 Excel 批量导入凭证、库存商品、进销存台账等数据</p>
    </div>

    <!-- 步骤条 -->
    <el-steps :active="currentStep" finish-status="success" align-center class="steps-bar">
      <el-step title="选择模板 & 上传文件" />
      <el-step title="预览 & 校验" />
      <el-step title="导入结果" />
    </el-steps>

    <!-- 步骤1: 选择模板 + 上传文件 -->
    <div v-if="currentStep === 0" class="step-content">
      <el-row :gutter="24">
        <el-col :span="12">
          <el-card shadow="never">
            <template #header><span>选择导入类型</span></template>
            <div class="template-list">
              <div
                v-for="tpl in importTemplates"
                :key="tpl.name"
                class="import-template-card"
                :class="{ active: selectedTemplate === tpl.name }"
                @click="selectedTemplate = tpl.name"
              >
                <div class="tpl-name">{{ tpl.label }}</div>
                <div class="tpl-info">
                  必填列 {{ tpl.required_columns.length }} 个，可选列 {{ tpl.optional_columns.length }} 个
                </div>
              </div>
            </div>

            <!-- 项目ID -->
            <el-form-item label="项目ID" style="margin-top: 16px;">
              <el-input v-model.number="importForm.project_id" placeholder="输入项目ID" />
            </el-form-item>
            <el-form-item label="账簿ID" v-if="selectedTemplate === 'voucher'">
              <el-input v-model.number="importForm.ledger_id" placeholder="凭证导入必填" />
            </el-form-item>
          </el-card>
        </el-col>

        <el-col :span="12">
          <el-card shadow="never">
            <template #header><span>上传Excel文件</span></template>
            <el-upload
              ref="uploadRef"
              drag
              :auto-upload="false"
              :limit="1"
              accept=".xlsx,.xls"
              :on-change="handleFileChange"
              :on-remove="handleFileRemove"
            >
              <el-icon :size="48" class="upload-icon"><UploadFilled /></el-icon>
              <div class="el-upload__text">拖拽文件到此处，或 <em>点击上传</em></div>
              <template #tip>
                <div class="el-upload__tip">支持 .xlsx / .xls 格式，单文件最大 50MB</div>
              </template>
            </el-upload>

            <!-- 列要求说明 -->
            <div v-if="selectedTemplateInfo" class="column-requirements">
              <h4>列要求</h4>
              <div>
                <span class="req-label">必填列：</span>
                <el-tag v-for="col in selectedTemplateInfo.required_columns" :key="col" size="small" type="danger" style="margin: 2px;">
                  {{ col }}
                </el-tag>
              </div>
              <div style="margin-top: 8px;">
                <span class="req-label">可选列：</span>
                <el-tag v-for="col in selectedTemplateInfo.optional_columns" :key="col" size="small" type="info" style="margin: 2px;">
                  {{ col }}
                </el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <div class="step-actions">
        <el-button type="primary" :disabled="!canPreview" :loading="previewLoading" @click="handlePreview">
          预览数据
        </el-button>
      </div>
    </div>

    <!-- 步骤2: 预览 & 校验 -->
    <div v-if="currentStep === 1" class="step-content">
      <el-card shadow="never">
        <template #header>
          <div class="preview-header">
            <span>数据预览</span>
            <div class="preview-stats">
              <el-tag type="info">工作表: {{ previewData.sheet_name }}</el-tag>
              <el-tag type="success">总行数: {{ previewData.total_rows }}</el-tag>
              <el-tag>映射字段: {{ previewData.mapped_fields?.length || 0 }} 个</el-tag>
            </div>
          </div>
        </template>

        <!-- 校验错误 -->
        <el-alert v-if="!previewData.valid" type="error" :closable="false" show-icon style="margin-bottom: 16px;">
          {{ previewData.error }}
        </el-alert>

        <!-- 列映射 -->
        <div v-if="previewData.column_mapping" class="mapping-info">
          <h4>列映射关系</h4>
          <div class="mapping-grid">
            <el-tag v-for="(field, excelCol) in previewData.column_mapping" :key="excelCol" size="small" style="margin: 2px;">
              {{ excelCol }} → {{ field }}
            </el-tag>
          </div>
        </div>

        <!-- 预览表格 -->
        <el-table :data="previewData.preview || []" border size="small" max-height="400" style="margin-top: 16px;">
          <el-table-column type="index" label="#" width="50" />
          <el-table-column v-for="field in (previewData.mapped_fields || [])" :key="field" :prop="field" :label="field" min-width="120" show-overflow-tooltip />
        </el-table>
      </el-card>

      <div class="step-actions">
        <el-button @click="currentStep = 0">上一步</el-button>
        <el-button type="primary" :disabled="!previewData.valid" :loading="importLoading" @click="handleImport">
          确认导入 {{ previewData.total_rows }} 条数据
        </el-button>
      </div>
    </div>

    <!-- 步骤3: 导入结果 -->
    <div v-if="currentStep === 2" class="step-content">
      <el-result
        :icon="importResult.failed > 0 ? 'warning' : 'success'"
        :title="importResult.failed > 0 ? '导入完成（部分失败）' : '导入成功'"
        :subtitle="'共 ' + importResult.total + ' 条，成功 ' + importResult.success + ' 条，失败 ' + importResult.failed + ' 条'"
      >
        <template #extra>
          <!-- 错误详情 -->
          <div v-if="importResult.errors?.length > 0" class="error-list">
            <h4>错误详情</h4>
            <el-scrollbar max-height="300">
              <div v-for="(err, idx) in importResult.errors" :key="idx" class="error-item">
                {{ err }}
              </div>
            </el-scrollbar>
          </div>
          <div class="step-actions">
            <el-button type="primary" @click="handleReset">继续导入</el-button>
            <el-button @click="$router.push('/audit-project')">查看项目</el-button>
          </div>
        </template>
      </el-result>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { getImportTemplates, previewImport, executeImport } from '@/api/importData'

const currentStep = ref(0)
const importTemplates = ref([])
const selectedTemplate = ref('')
const selectedFile = ref(null)
const previewLoading = ref(false)
const importLoading = ref(false)
const previewData = ref({})
const importResult = ref({})

const importForm = ref({
  project_id: null,
  ledger_id: null,
})

const selectedTemplateInfo = computed(() => {
  return importTemplates.value.find(t => t.name === selectedTemplate.value)
})

const canPreview = computed(() => {
  return selectedTemplate.value && selectedFile.value && importForm.value.project_id
})

const fetchTemplates = async () => {
  try {
    const res = await getImportTemplates()
    importTemplates.value = res.data || []
    if (importTemplates.value.length > 0) {
      selectedTemplate.value = importTemplates.value[0].name
    }
  } catch (e) {
    console.error('获取导入模板失败', e)
  }
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const handleFileRemove = () => {
  selectedFile.value = null
}

const handlePreview = async () => {
  if (!selectedFile.value || !selectedTemplate.value) return
  previewLoading.value = true
  try {
    const fd = new FormData()
    fd.append('template', selectedTemplate.value)
    fd.append('file', selectedFile.value)
    fd.append('sheet_index', '0')
    const res = await previewImport(fd)
    previewData.value = res.data || {}
    currentStep.value = 1
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '预览失败')
  } finally {
    previewLoading.value = false
  }
}

const handleImport = async () => {
  if (!selectedFile.value || !selectedTemplate.value) return
  importLoading.value = true
  try {
    const fd = new FormData()
    fd.append('template', selectedTemplate.value)
    fd.append('file', selectedFile.value)
    fd.append('project_id', importForm.value.project_id)
    if (importForm.value.ledger_id) {
      fd.append('ledger_id', importForm.value.ledger_id)
    }
    fd.append('sheet_index', '0')
    fd.append('skip_header', 'true')
    const res = await executeImport(fd)
    importResult.value = res.data || {}
    currentStep.value = 2
    ElMessage.success(res.message || '导入完成')
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '导入失败')
  } finally {
    importLoading.value = false
  }
}

const handleReset = () => {
  currentStep.value = 0
  selectedFile.value = null
  previewData.value = {}
  importResult.value = {}
}

onMounted(fetchTemplates)
</script>

<style scoped>
.data-import-page {
  padding: 20px;
}
.page-header {
  margin-bottom: 20px;
}
.page-header h2 {
  margin: 0 0 4px 0;
  font-size: 20px;
}
.page-desc {
  margin: 0;
  color: #909399;
  font-size: 13px;
}
.steps-bar {
  margin-bottom: 30px;
}
.step-content {
  min-height: 400px;
}
.step-actions {
  margin-top: 24px;
  text-align: center;
}
.template-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.import-template-card {
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s;
}
.import-template-card:hover {
  border-color: #409eff;
}
.import-template-card.active {
  border-color: #409eff;
  background: #ecf5ff;
}
.tpl-name {
  font-weight: 600;
  font-size: 15px;
  margin-bottom: 4px;
}
.tpl-info {
  font-size: 12px;
  color: #909399;
}
.upload-icon {
  color: #c0c4cc;
}
.column-requirements {
  margin-top: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 6px;
}
.column-requirements h4 {
  margin: 0 0 8px 0;
  font-size: 13px;
}
.req-label {
  font-size: 12px;
  color: #606266;
  font-weight: 600;
}
.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.preview-stats {
  display: flex;
  gap: 8px;
}
.mapping-info {
  margin-bottom: 12px;
}
.mapping-info h4 {
  margin: 0 0 8px 0;
  font-size: 13px;
}
.mapping-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.error-list {
  max-width: 500px;
  margin: 0 auto 20px;
  text-align: left;
}
.error-list h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #f56c6c;
}
.error-item {
  padding: 6px 0;
  font-size: 13px;
  color: #606266;
  border-bottom: 1px solid #ebeef5;
}
</style>
