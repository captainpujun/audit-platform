<template>
  <div class="report-generate-page">
    <div class="page-header">
      <h2>生成报告</h2>
    </div>

    <!-- 步骤条 -->
    <el-steps :active="currentStep" finish-status="success" align-center class="steps-bar">
      <el-step title="选择模板" />
      <el-step title="配置参数" />
      <el-step title="生成预览" />
    </el-steps>

    <!-- 步骤1: 选择模板 -->
    <div v-if="currentStep === 0" class="step-content">
      <div class="template-grid">
        <div
          v-for="tpl in templates"
          :key="tpl.id"
          class="template-card"
          :class="{ active: selectedTemplate?.id === tpl.id }"
          @click="selectedTemplate = tpl"
        >
          <div class="template-card-header">
            <el-icon :size="32"><Document /></el-icon>
          </div>
          <div class="template-card-body">
            <h4>{{ tpl.name }}</h4>
            <el-tag size="small">{{ typeLabels[tpl.type] || tpl.type }}</el-tag>
            <p>{{ tpl.description || '暂无描述' }}</p>
          </div>
        </div>
      </div>
      <div v-if="templates.length === 0 && !loading" class="empty-tip">
        <el-empty description="暂无可用模板，请先到「报告模板」页面创建模板">
          <el-button type="primary" @click="$router.push('/report/templates')">去创建模板</el-button>
        </el-empty>
      </div>
      <div class="step-actions">
        <el-button type="primary" :disabled="!selectedTemplate" @click="currentStep = 1">下一步</el-button>
      </div>
    </div>

    <!-- 步骤2: 配置参数 -->
    <div v-if="currentStep === 1" class="step-content">
      <el-row :gutter="24">
        <!-- 左侧：配置表单 -->
        <el-col :span="10">
          <el-form :model="genForm" label-width="100px">
            <el-form-item label="报告标题">
              <el-input v-model="genForm.title" :placeholder="selectedTemplate?.name + ' - ' + today" />
            </el-form-item>
            <el-form-item label="关联项目">
              <el-input v-model.number="genForm.project_id" placeholder="项目ID（可选）" />
            </el-form-item>
            <el-form-item label="分析期间" v-if="needsPeriod">
              <el-date-picker
                v-model="genForm.period"
                type="month"
                placeholder="选择月份"
                value-format="YYYY-MM"
                style="width: 100%;"
              />
            </el-form-item>
            <el-form-item label="AI模型">
              <el-select v-model="genForm.ai_model" placeholder="选择AI模型" style="width: 100%;">
                <el-option label="GPT-4o" value="gpt-4o" />
                <el-option label="GPT-4o-mini" value="gpt-4o-mini" />
                <el-option label="Claude-3" value="claude-3-sonnet" />
              </el-select>
            </el-form-item>
            <el-form-item label="输出格式">
              <el-radio-group v-model="genForm.format">
                <el-radio value="html">HTML</el-radio>
              </el-radio-group>
            </el-form-item>

            <!-- 自动填充按钮 -->
            <el-divider>数据来源</el-divider>
            <el-form-item>
              <el-button
                type="success"
                :icon="MagicStick"
                :loading="autoLoading"
                @click="handleAutoFill"
              >
                自动从数据库填充数据
              </el-button>
            </el-form-item>

            <!-- 变量说明（折叠） -->
            <el-collapse>
              <el-collapse-item title="查看模板变量说明" name="vars">
                <el-descriptions :column="1" border size="small">
                  <el-descriptions-item v-for="(desc, name) in templateVars" :key="name" :label="'{{' + name + '}}'">
                    {{ desc }}
                  </el-descriptions-item>
                </el-descriptions>
              </el-collapse-item>
            </el-collapse>
          </el-form>
        </el-col>

        <!-- 右侧：数据预览/编辑 -->
        <el-col :span="14">
          <el-card shadow="never" class="data-card">
            <template #header>
              <div class="data-card-header">
                <span>数据上下文</span>
                <div>
                  <el-button size="small" @click="handleFormatJson">格式化</el-button>
                  <el-button size="small" @click="handleClearData">清空</el-button>
                </div>
              </div>
            </template>

            <!-- 数据预览表格 -->
            <div v-if="hasAutoData" class="data-preview">
              <el-alert type="success" :closable="false" show-icon style="margin-bottom: 12px;">
                已自动填充 {{ Object.keys(autoData).length }} 个字段，可在下方编辑或直接生成
              </el-alert>
              <el-table :data="dataPreviewRows" border size="small" max-height="360">
                <el-table-column prop="key" label="字段名" width="200">
                  <template #default="{ row }">
                    <code>{{ row.key }}</code>
                  </template>
                </el-table-column>
                <el-table-column prop="value" label="值" min-width="200">
                  <template #default="{ row }">
                    <span v-if="row.isArray" class="array-badge">
                      <el-tag size="small" type="info">{{ row.value }}</el-tag>
                    </span>
                    <span v-else>{{ row.value }}</span>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="80" align="center">
                  <template #default="{ row }">
                    <el-button size="small" type="danger" text @click="handleRemoveField(row.key)">移除</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <div class="edit-json-link">
                <el-button text type="primary" size="small" @click="showJsonEditor = !showJsonEditor">
                  {{ showJsonEditor ? '收起JSON编辑器' : '展开JSON编辑器' }}
                </el-button>
              </div>
            </div>

            <!-- JSON编辑器 -->
            <el-input
              v-if="!hasAutoData || showJsonEditor"
              v-model="genForm.dataContextStr"
              type="textarea"
              :rows="hasAutoData ? 8 : 16"
              placeholder='{"total_stock_balance": 1234567, "turnover_days": 45, ...}'
              style="font-family: 'Cascadia Code', 'Fira Code', monospace;"
            />
          </el-card>
        </el-col>
      </el-row>

      <div class="step-actions">
        <el-button @click="currentStep = 0">上一步</el-button>
        <el-button type="primary" @click="handleGenerate" :loading="generating">生成报告</el-button>
      </div>
    </div>

    <!-- 步骤3: 生成预览 -->
    <div v-if="currentStep === 2" class="step-content">
      <el-result
        v-if="generatedReport"
        icon="success"
        :title="'报告生成成功'"
        :subtitle="'报告ID: ' + generatedReport.id"
      >
        <template #extra>
          <div class="report-preview-info">
            <el-descriptions :column="2" border size="small">
              <el-descriptions-item label="报告标题">{{ generatedReport.title }}</el-descriptions-item>
              <el-descriptions-item label="AI模型">{{ generatedReport.ai_model }}</el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag size="small">草稿</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="生成时间">{{ formatTime(generatedReport.created_at) }}</el-descriptions-item>
            </el-descriptions>
          </div>
          <div v-if="generatedReport.ai_summary" class="ai-summary-box">
            <h4>AI摘要</h4>
            <pre>{{ generatedReport.ai_summary }}</pre>
          </div>
          <div class="step-actions">
            <el-button @click="handleViewReport">查看完整报告</el-button>
            <el-button type="primary" @click="handleNewReport">生成新报告</el-button>
            <el-button @click="$router.push('/report/list')">查看所有报告</el-button>
          </div>
        </template>
      </el-result>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Document, MagicStick } from '@element-plus/icons-vue'
import {
  getReportTemplates,
  getTemplateVariables,
  getAutoData,
  generateReport,
} from '@/api/report'

const router = useRouter()
const loading = ref(false)
const generating = ref(false)
const autoLoading = ref(false)
const currentStep = ref(0)
const templates = ref([])
const selectedTemplate = ref(null)
const templateVars = ref({})
const generatedReport = ref(null)
const autoData = ref(null)
const showJsonEditor = ref(false)

const today = new Date().toISOString().slice(0, 10)

const typeLabels = {
  inventory_monthly: '库存月度分析',
  audit_finding: '审计发现',
  risk_assessment: '风险评估',
  custom: '自定义',
}

const genForm = reactive({
  title: '',
  project_id: null,
  period: null,
  ai_model: 'gpt-4o',
  format: 'html',
  dataContextStr: '{}',
})

// 是否需要期间选择
const needsPeriod = computed(() => {
  return selectedTemplate.value?.type === 'inventory_monthly'
})

// 是否有自动填充数据
const hasAutoData = computed(() => {
  return autoData.value && Object.keys(autoData.value).length > 0
})

// 数据预览行
const dataPreviewRows = computed(() => {
  if (!autoData.value) return []
  return Object.entries(autoData.value).map(([key, value]) => ({
    key,
    value: Array.isArray(value) ? `[${value.length}条记录]` : String(value),
    isArray: Array.isArray(value),
  }))
})

const formatTime = (t) => t ? new Date(t).toLocaleString('zh-CN') : '-'

const fetchTemplates = async () => {
  loading.value = true
  try {
    const res = await getReportTemplates({ firm_id: 1, page_size: 100 })
    templates.value = res.data?.data || []
  } catch (e) {
    console.error('获取模板失败', e)
  } finally {
    loading.value = false
  }
}

// 当选中模板变化时，获取变量说明
watch(selectedTemplate, async (tpl) => {
  if (!tpl) {
    templateVars.value = {}
    return
  }
  try {
    const res = await getTemplateVariables(tpl.type)
    templateVars.value = res.data?.variables || {}
  } catch {
    templateVars.value = {}
  }
  genForm.title = tpl.name + ' - ' + today
  // 重置数据
  autoData.value = null
  genForm.dataContextStr = '{}'
})

// 自动填充数据
const handleAutoFill = async () => {
  if (!selectedTemplate.value) return
  autoLoading.value = true
  try {
    const params = {}
    if (genForm.project_id) params.project_id = genForm.project_id
    if (genForm.period) params.period = genForm.period
    const res = await getAutoData(selectedTemplate.value.type, params)
    autoData.value = res.data || {}
    // 同步到JSON编辑器
    genForm.dataContextStr = JSON.stringify(autoData.value, null, 2)
    ElMessage.success('数据自动填充成功')
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '自动填充失败，请手动输入数据')
  } finally {
    autoLoading.value = false
  }
}

// 格式化JSON
const handleFormatJson = () => {
  try {
    const parsed = JSON.parse(genForm.dataContextStr)
    genForm.dataContextStr = JSON.stringify(parsed, null, 2)
  } catch {
    ElMessage.warning('JSON格式错误，无法格式化')
  }
}

// 清空数据
const handleClearData = () => {
  autoData.value = null
  genForm.dataContextStr = '{}'
}

// 移除单个字段
const handleRemoveField = (key) => {
  if (!autoData.value) return
  const { [key]: _, ...rest } = autoData.value
  autoData.value = rest
  genForm.dataContextStr = JSON.stringify(autoData.value, null, 2)
}

const handleGenerate = async () => {
  if (!selectedTemplate.value) return

  // 解析JSON数据上下文
  let dataContext = {}
  try {
    dataContext = JSON.parse(genForm.dataContextStr || '{}')
  } catch {
    ElMessage.error('数据上下文JSON格式错误，请检查')
    return
  }

  generating.value = true
  try {
    const res = await generateReport({
      template_id: selectedTemplate.value.id,
      project_id: genForm.project_id || undefined,
      title: genForm.title || selectedTemplate.value.name + ' - ' + today,
      data_context: dataContext,
      ai_model: genForm.ai_model,
      format: genForm.format,
    })
    generatedReport.value = res.data
    currentStep.value = 2
    ElMessage.success('报告生成成功')
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '报告生成失败')
  } finally {
    generating.value = false
  }
}

const handleViewReport = () => {
  if (generatedReport.value) {
    router.push(`/report/list`)
  }
}

const handleNewReport = () => {
  currentStep.value = 0
  selectedTemplate.value = null
  generatedReport.value = null
  autoData.value = null
  genForm.dataContextStr = '{}'
  genForm.project_id = null
  genForm.period = null
}

onMounted(fetchTemplates)
</script>

<style scoped>
.report-generate-page {
  padding: 20px;
}
.page-header {
  margin-bottom: 20px;
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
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
.template-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}
.template-card {
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s;
  text-align: center;
}
.template-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.15);
}
.template-card.active {
  border-color: #409eff;
  background: #ecf5ff;
}
.template-card-header {
  margin-bottom: 12px;
  color: #409eff;
}
.template-card-body h4 {
  margin: 0 0 8px 0;
  font-size: 15px;
}
.template-card-body p {
  margin: 8px 0 0 0;
  font-size: 12px;
  color: #909399;
}
.data-card {
  min-height: 400px;
}
.data-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.data-preview {
  margin-bottom: 12px;
}
.array-badge {
  font-size: 12px;
}
.edit-json-link {
  margin-top: 8px;
  text-align: center;
}
.report-preview-info {
  max-width: 500px;
  margin: 0 auto 20px;
  text-align: left;
}
.ai-summary-box {
  max-width: 600px;
  margin: 0 auto 20px;
  text-align: left;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
}
.ai-summary-box h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #303133;
}
.ai-summary-box pre {
  margin: 0;
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.6;
  color: #606266;
}
.empty-tip {
  padding: 40px 0;
}
</style>
