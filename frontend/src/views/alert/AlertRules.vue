<template>
  <div class="alert-rules-page">
    <!-- 顶部操作栏 -->
    <div class="page-header">
      <div class="header-left">
        <el-select v-model="queryForm.module" placeholder="关联模块" clearable style="width: 150px" @change="fetchList">
          <el-option label="库存分析" value="inventory" />
          <el-option label="审计底稿" value="workpaper" />
          <el-option label="凭证管理" value="voucher" />
          <el-option label="错报整改" value="rectification" />
        </el-select>
        <el-select v-model="queryForm.enabled" placeholder="启用状态" clearable style="width: 120px" @change="fetchList">
          <el-option label="启用" :value="1" />
          <el-option label="禁用" :value="0" />
        </el-select>
      </div>
      <el-button type="primary" :icon="Plus" @click="openDialog('create')">新建规则</el-button>
    </div>

    <!-- 规则列表 -->
    <el-table :data="tableData" v-loading="loading" stripe border style="width: 100%">
      <el-table-column prop="name" label="规则名称" min-width="160" show-overflow-tooltip />
      <el-table-column prop="module" label="关联模块" width="120">
        <template #default="{ row }">
          <el-tag :type="moduleTagType(row.module)" size="small">{{ moduleLabel(row.module) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="触发条件" min-width="220">
        <template #default="{ row }">
          <span class="condition-text">
            {{ row.condition_field }} {{ opLabel(row.condition_op) }} {{ row.condition_value }}
          </span>
        </template>
      </el-table-column>
      <el-table-column prop="severity" label="严重程度" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="severityType(row.severity)" size="small" effect="dark">
            {{ severityLabel(row.severity) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="notify_method" label="通知方式" width="100" align="center">
        <template #default="{ row }">
          {{ notifyLabel(row.notify_method) }}
        </template>
      </el-table-column>
      <el-table-column prop="enabled" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-switch
            v-model="row.enabled"
            :active-value="1"
            :inactive-value="0"
            @change="handleToggleEnabled(row)"
          />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleTest(row)">测试</el-button>
          <el-button type="primary" link size="small" @click="openDialog('edit', row)">编辑</el-button>
          <el-popconfirm title="确定删除该规则？" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button type="danger" link size="small">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-wrap">
      <el-pagination
        v-model:current-page="queryForm.page"
        v-model:page-size="queryForm.page_size"
        :page-sizes="[20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchList"
        @current-change="fetchList"
      />
    </div>

    <!-- 新建/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogType === 'create' ? '新建告警规则' : '编辑告警规则'"
      width="600px"
      destroy-on-close
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="规则名称" prop="name">
          <el-input v-model="formData.name" placeholder="如：库存周转天数过高" maxlength="200" />
        </el-form-item>
        <el-form-item label="关联模块" prop="module">
          <el-select v-model="formData.module" placeholder="选择模块" style="width: 100%">
            <el-option label="库存分析" value="inventory" />
            <el-option label="审计底稿" value="workpaper" />
            <el-option label="凭证管理" value="voucher" />
            <el-option label="错报整改" value="rectification" />
          </el-select>
        </el-form-item>
        <el-form-item label="触发条件" required>
          <div class="condition-row">
            <el-form-item prop="condition_field" class="cond-item">
              <el-input v-model="formData.condition_field" placeholder="字段名，如 turnover_days" />
            </el-form-item>
            <el-form-item prop="condition_op" class="cond-item">
              <el-select v-model="formData.condition_op" placeholder="运算符" style="width: 100%">
                <el-option label="> 大于" value="gt" />
                <el-option label="< 小于" value="lt" />
                <el-option label=">= 大于等于" value="gte" />
                <el-option label="<= 小于等于" value="lte" />
                <el-option label="= 等于" value="eq" />
                <el-option label="!= 不等于" value="neq" />
                <el-option label="包含" value="contains" />
              </el-select>
            </el-form-item>
            <el-form-item prop="condition_value" class="cond-item">
              <el-input v-model="formData.condition_value" placeholder="阈值" />
            </el-form-item>
          </div>
        </el-form-item>
        <el-form-item label="严重程度" prop="severity">
          <el-radio-group v-model="formData.severity">
            <el-radio-button :value="1">低</el-radio-button>
            <el-radio-button :value="2">中</el-radio-button>
            <el-radio-button :value="3">高</el-radio-button>
            <el-radio-button :value="4">紧急</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="通知方式" prop="notify_method">
          <el-radio-group v-model="formData.notify_method">
            <el-radio value="site">站内通知</el-radio>
            <el-radio value="email">邮件</el-radio>
            <el-radio value="sms">短信</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="启用状态">
          <el-switch v-model="formData.enabled" :active-value="1" :inactive-value="0" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ dialogType === 'create' ? '创建' : '保存' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 测试弹窗 -->
    <el-dialog v-model="testDialogVisible" title="测试告警规则" width="500px" destroy-on-close>
      <p style="margin-bottom: 12px; color: #666;">输入测试数据，验证规则是否触发：</p>
      <el-form label-width="100px">
        <el-form-item :label="testRule?.condition_field || '字段值'">
          <el-input v-model="testValue" :placeholder="`输入 ${testRule?.condition_field} 的值`" />
        </el-form-item>
      </el-form>
      <div v-if="testResult !== null" class="test-result" :class="testResult.triggered ? 'triggered' : 'not-triggered'">
        <el-icon :size="20"><component :is="testResult.triggered ? 'Warning' : 'CircleCheck'" /></el-icon>
        <span>{{ testResult.message }}</span>
      </div>
      <template #footer>
        <el-button @click="testDialogVisible = false">关闭</el-button>
        <el-button type="primary" :loading="testLoading" @click="executeTest">执行测试</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus, Warning, CircleCheck } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import {
  getAlertRules, createAlertRule, updateAlertRule, deleteAlertRule, testAlertRule,
} from '@/api/alert'

// 查询
const queryForm = reactive({ module: null, enabled: null, page: 1, page_size: 20 })
const tableData = ref([])
const total = ref(0)
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const res = await getAlertRules(queryForm)
    const data = res.data?.data || res.data
    tableData.value = data?.data || data || []
    total.value = data?.total || 0
  } finally {
    loading.value = false
  }
}

// 新建/编辑
const dialogVisible = ref(false)
const dialogType = ref('create')
const formRef = ref(null)
const submitting = ref(false)
const editingId = ref(null)
const defaultForm = {
  name: '', module: '', condition_field: '', condition_op: 'gt', condition_value: '',
  severity: 2, notify_method: 'site', enabled: 1,
}
const formData = reactive({ ...defaultForm })
const formRules = {
  name: [{ required: true, message: '请输入规则名称', trigger: 'blur' }],
  module: [{ required: true, message: '请选择关联模块', trigger: 'change' }],
  condition_field: [{ required: true, message: '请输入监控字段', trigger: 'blur' }],
  condition_op: [{ required: true, message: '请选择运算符', trigger: 'change' }],
  condition_value: [{ required: true, message: '请输入阈值', trigger: 'blur' }],
  severity: [{ required: true, message: '请选择严重程度', trigger: 'change' }],
}

function openDialog(type, row) {
  dialogType.value = type
  if (type === 'edit' && row) {
    editingId.value = row.id
    Object.assign(formData, {
      name: row.name, module: row.module, condition_field: row.condition_field,
      condition_op: row.condition_op, condition_value: row.condition_value,
      severity: row.severity, notify_method: row.notify_method, enabled: row.enabled,
    })
  } else {
    editingId.value = null
    Object.assign(formData, defaultForm)
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
  } catch { return }

  submitting.value = true
  try {
    if (dialogType.value === 'create') {
      await createAlertRule({ ...formData, firm_id: 1 })
      ElMessage.success('规则创建成功')
    } else {
      await updateAlertRule(editingId.value, { ...formData })
      ElMessage.success('规则更新成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (e) {
    ElMessage.error(e?.response?.data?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

// 启用/禁用
async function handleToggleEnabled(row) {
  try {
    await updateAlertRule(row.id, { enabled: row.enabled })
    ElMessage.success(row.enabled ? '已启用' : '已禁用')
  } catch {
    row.enabled = row.enabled ? 0 : 1
    ElMessage.error('操作失败')
  }
}

// 删除
async function handleDelete(id) {
  try {
    await deleteAlertRule(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) {
    ElMessage.error(e?.response?.data?.message || '删除失败')
  }
}

// 测试
const testDialogVisible = ref(false)
const testRule = ref(null)
const testValue = ref('')
const testResult = ref(null)
const testLoading = ref(false)

function handleTest(row) {
  testRule.value = row
  testValue.value = ''
  testResult.value = null
  testDialogVisible.value = true
}

async function executeTest() {
  testLoading.value = true
  try {
    const data = {}
    data[testRule.value.condition_field] = testValue.value
    const res = await testAlertRule(testRule.value.id, data)
    testResult.value = res.data?.data || res.data
  } catch (e) {
    ElMessage.error(e?.response?.data?.message || '测试失败')
  } finally {
    testLoading.value = false
  }
}

// 辅助函数
const MODULE_LABELS = { inventory: '库存分析', workpaper: '审计底稿', voucher: '凭证管理', rectification: '错报整改' }
const MODULE_TAG = { inventory: '', workpaper: 'success', voucher: 'warning', rectification: 'danger' }
const OP_LABELS = { gt: '>', lt: '<', gte: '≥', lte: '≤', eq: '=', neq: '≠', contains: '包含' }
const SEVERITY_LABELS = { 1: '低', 2: '中', 3: '高', 4: '紧急' }
const SEVERITY_TYPES = { 1: 'info', 2: 'warning', 3: 'danger', 4: 'danger' }
const NOTIFY_LABELS = { site: '站内通知', email: '邮件', sms: '短信' }

function moduleLabel(m) { return MODULE_LABELS[m] || m }
function moduleTagType(m) { return MODULE_TAG[m] || '' }
function opLabel(op) { return OP_LABELS[op] || op }
function severityLabel(s) { return SEVERITY_LABELS[s] || s }
function severityType(s) { return SEVERITY_TYPES[s] || '' }
function notifyLabel(n) { return NOTIFY_LABELS[n] || n }

onMounted(fetchList)
</script>

<style scoped>
.alert-rules-page { padding: 0; }
.page-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 16px;
}
.header-left { display: flex; gap: 12px; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
.condition-row { display: flex; gap: 8px; width: 100%; }
.cond-item { flex: 1; margin-bottom: 0; }
.condition-text { font-family: 'Courier New', monospace; font-size: 13px; color: #e6a23c; }
.test-result {
  display: flex; align-items: center; gap: 8px; padding: 12px;
  border-radius: 6px; margin-top: 12px;
}
.test-result.triggered { background: #fef0f0; color: #f56c6c; }
.test-result.not-triggered { background: #f0f9eb; color: #67c23a; }
</style>
