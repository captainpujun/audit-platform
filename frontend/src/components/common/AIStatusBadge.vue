<template>
  <div class="ai-status-badge" v-if="level">
    <el-tooltip :content="tooltipText" placement="top">
      <el-tag :type="tagType" :size="size" effect="dark" class="badge-tag">
        <el-icon class="badge-icon"><Warning /></el-icon>
        {{ levelText }}
      </el-tag>
    </el-tooltip>
    <span v-if="showConfidence && confidence != null" class="confidence-text">
      {{ (confidence * 100).toFixed(0) }}%
    </span>
  </div>
  <div v-else class="ai-status-badge">
    <el-tag size="small" type="info" effect="plain">未分析</el-tag>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Warning } from '@element-plus/icons-vue'

const props = defineProps({
  /** AI风险等级: high / medium / low / none */
  level: {
    type: String,
    default: '',
    validator: (val) => ['', 'high', 'medium', 'low', 'none'].includes(val)
  },
  /** AI置信度 0~1 */
  confidence: {
    type: Number,
    default: null
  },
  /** 是否显示置信度 */
  showConfidence: {
    type: Boolean,
    default: true
  },
  /** 标签尺寸 */
  size: {
    type: String,
    default: 'small'
  }
})

/** 等级 → 标签类型映射 */
const tagType = computed(() => {
  const map = {
    high: 'danger',
    medium: 'warning',
    low: 'success',
    none: 'info'
  }
  return map[props.level] || 'info'
})

/** 等级 → 中文文本映射 */
const levelText = computed(() => {
  const map = {
    high: '高风险',
    medium: '中风险',
    low: '低风险',
    none: '无风险'
  }
  return map[props.level] || '未知'
})

/** 提示文本 */
const tooltipText = computed(() => {
  const base = `AI风险评估：${levelText.value}`
  if (props.confidence != null) {
    return `${base}\n置信度：${(props.confidence * 100).toFixed(1)}%`
  }
  return base
})
</script>

<style scoped>
.ai-status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.badge-tag {
  display: inline-flex;
  align-items: center;
  gap: 2px;
}

.badge-icon {
  font-size: 12px;
}

.confidence-text {
  font-size: 11px;
  color: var(--el-text-color-secondary);
  white-space: nowrap;
}
</style>
