<template>
  <div class="ai-feature-slot" :class="{ 'slot-small': size === 'small' }">
    <el-button
      :type="btnType"
      :size="size"
      :loading="loading"
      :disabled="disabled"
      @click="handleTrigger"
    >
      <el-icon><MagicStick /></el-icon>
      <span v-if="showLabel" class="slot-label">{{ label }}</span>
    </el-button>

    <!-- AI分析结果弹窗 -->
    <el-dialog
      v-model="resultVisible"
      :title="label + ' - AI分析结果'"
      width="600px"
      destroy-on-close
    >
      <AIAnalysisResult
        v-if="analysisResult"
        :result="analysisResult"
        :feature-type="featureType"
      />
      <div v-else-if="loading" class="loading-placeholder">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>AI正在分析中，请稍候...</span>
      </div>
      <el-empty v-else description="暂无分析结果" />
      <template #footer>
        <el-button @click="resultVisible = false">关闭</el-button>
        <el-button type="primary" :disabled="!analysisResult" @click="handleExport">
          导出结果
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { MagicStick, Loading } from '@element-plus/icons-vue'
import { aiApi } from '@/api/ai'
import AIAnalysisResult from './AIAnalysisResult.vue'

const props = defineProps({
  /** AI功能类型标识 */
  featureType: {
    type: String,
    required: true
  },
  /** 按钮文本 */
  label: {
    type: String,
    default: 'AI分析'
  },
  /** 业务数据ID */
  bizId: {
    type: [String, Number],
    required: true
  },
  /** 业务数据类型 */
  bizType: {
    type: String,
    required: true
  },
  /** 按钮尺寸 */
  size: {
    type: String,
    default: 'default'
  },
  /** 是否显示文本标签 */
  showLabel: {
    type: Boolean,
    default: true
  },
  /** 按钮类型 */
  type: {
    type: String,
    default: 'warning'
  },
  /** 是否禁用 */
  disabled: {
    type: Boolean,
    default: false
  },
  /** 额外上下文数据 */
  context: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['success', 'error', 'complete'])

const loading = ref(false)
const resultVisible = ref(false)
const analysisResult = ref(null)

const btnType = computed(() => {
  if (analysisResult.value) return 'success'
  return props.type
})

/**
 * 触发AI分析
 */
async function handleTrigger() {
  if (loading.value) return

  loading.value = true
  analysisResult.value = null

  try {
    const response = await aiApi.analyze({
      feature_type: props.featureType,
      biz_id: props.bizId,
      biz_type: props.bizType,
      context: props.context
    })

    analysisResult.value = response.data || response
    resultVisible.value = true
    emit('success', analysisResult.value)
  } catch (error) {
    console.error('AI分析失败:', error)
    ElMessage.error(error.message || 'AI分析请求失败，请稍后重试')
    emit('error', error)
    // 降级：显示弹窗并提示
    resultVisible.value = true
  } finally {
    loading.value = false
    emit('complete')
  }
}

/**
 * 导出分析结果
 */
function handleExport() {
  if (!analysisResult.value) return

  const content = JSON.stringify(analysisResult.value, null, 2)
  const blob = new Blob([content], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `ai_analysis_${props.bizType}_${props.bizId}_${Date.now()}.json`
  link.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

/** 暴露方法供父组件调用 */
defineExpose({
  trigger: handleTrigger,
  getResult: () => analysisResult.value,
  clearResult: () => { analysisResult.value = null }
})
</script>

<style scoped>
.ai-feature-slot {
  display: inline-flex;
  align-items: center;
}

.slot-label {
  margin-left: 4px;
}

.slot-small .slot-label {
  display: none;
}

.loading-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 0;
  color: var(--el-text-color-secondary);
  gap: 12px;
}

.loading-placeholder .el-icon {
  font-size: 32px;
  color: var(--el-color-warning);
}
</style>
