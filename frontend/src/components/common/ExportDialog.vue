<template>
  <el-dialog title="数据导出" v-model="visible" width="520px" destroy-on-close>
    <el-form :model="form" label-width="80px">
      <!-- 模板选择 -->
      <el-form-item label="导出模板">
        <el-select
          v-model="form.template"
          placeholder="选择导出模板"
          style="width: 100%"
          @change="handleTemplateChange"
        >
          <el-option
            v-for="t in templates"
            :key="t.name"
            :label="t.label"
            :value="t.name"
          />
        </el-select>
      </el-form-item>

      <!-- 格式选择 -->
      <el-form-item label="导出格式">
        <el-radio-group v-model="form.format">
          <el-radio value="xlsx">Excel (.xlsx)</el-radio>
          <el-radio value="csv">CSV (.csv)</el-radio>
        </el-radio-group>
      </el-form-item>

      <!-- 列选择 -->
      <el-form-item v-if="availableColumns.length > 0" label="选择列">
        <div class="column-select-all">
          <el-checkbox
            v-model="selectAll"
            :indeterminate="isIndeterminate"
            @change="handleSelectAll"
          >全选</el-checkbox>
        </div>
        <el-checkbox-group v-model="form.columns">
          <el-checkbox
            v-for="col in availableColumns"
            :key="col.key"
            :value="col.key"
          >{{ col.title }}</el-checkbox>
        </el-checkbox-group>
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="exporting" @click="handleExport">
        <el-icon><Download /></el-icon>
        导出
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { Download } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getExportTemplates, getExportTemplateDetail, generateExport } from '@/api/export'

const props = defineProps({
  /** 预设模板名（可选，跳过模板选择） */
  presetTemplate: { type: String, default: '' },
  /** 预设筛选条件 */
  filters: { type: Object, default: () => ({}) },
})

const visible = defineModel({ type: Boolean, default: false })

const templates = ref([])
const availableColumns = ref([])
const exporting = ref(false)

const form = reactive({
  template: '',
  format: 'xlsx',
  columns: [],
})

const selectAll = computed({
  get: () => form.columns.length === availableColumns.value.length && availableColumns.value.length > 0,
  set: () => {},
})

const isIndeterminate = computed(() => {
  const checked = form.columns.length
  return checked > 0 && checked < availableColumns.value.length
})

// 打开时加载模板列表
watch(visible, async (val) => {
  if (val) {
    await loadTemplates()
    if (props.presetTemplate) {
      form.template = props.presetTemplate
      await handleTemplateChange(props.presetTemplate)
    }
  }
})

async function loadTemplates() {
  try {
    const res = await getExportTemplates()
    templates.value = res.data || []
  } catch (e) {
    console.error('加载模板失败:', e)
    templates.value = []
  }
}

async function handleTemplateChange(name) {
  if (!name) {
    availableColumns.value = []
    form.columns = []
    return
  }
  try {
    const res = await getExportTemplateDetail(name)
    availableColumns.value = res.data?.columns || []
    // 默认全选
    form.columns = availableColumns.value.map((c) => c.key)
  } catch (e) {
    console.error('加载模板详情失败:', e)
    availableColumns.value = []
    form.columns = []
  }
}

function handleSelectAll(val) {
  if (val) {
    form.columns = availableColumns.value.map((c) => c.key)
  } else {
    form.columns = []
  }
}

async function handleExport() {
  if (!form.template) {
    ElMessage.warning('请选择导出模板')
    return
  }
  if (form.columns.length === 0) {
    ElMessage.warning('请至少选择一列')
    return
  }

  exporting.value = true
  try {
    // 构建自定义列配置
    const customColumns = availableColumns.value.filter((c) =>
      form.columns.includes(c.key)
    )

    const res = await generateExport({
      template: form.template,
      format: form.format,
      filters: props.filters,
      custom_columns: customColumns,
    })

    // 下载文件
    const blob = new Blob([res], {
      type:
        form.format === 'csv'
          ? 'text/csv;charset=utf-8'
          : 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${form.template}_${Date.now()}.${form.format}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)

    ElMessage.success('导出成功')
    visible.value = false
  } catch (e) {
    console.error('导出失败:', e)
    ElMessage.error('导出失败，请重试')
  } finally {
    exporting.value = false
  }
}
</script>

<style scoped>
.column-select-all {
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}
</style>
