<template>
  <div class="ai-analysis-result">
    <!-- 风险等级头部 -->
    <div class="result-header" :class="`risk-${riskLevel}`">
      <div class="risk-badge">
        <el-icon :size="20"><Warning /></el-icon>
        <span>{{ riskLevelText }}</span>
      </div>
      <div class="confidence" v-if="result.confidence != null">
        置信度：{{ (result.confidence * 100).toFixed(1) }}%
      </div>
    </div>

    <!-- 分析摘要 -->
    <div class="result-section" v-if="result.summary">
      <h4 class="section-title">
        <el-icon><Document /></el-icon> 分析摘要
      </h4>
      <p class="section-content">{{ result.summary }}</p>
    </div>

    <!-- 关键发现 -->
    <div class="result-section" v-if="result.findings && result.findings.length">
      <h4 class="section-title">
        <el-icon><Search /></el-icon> 关键发现
      </h4>
      <ul class="findings-list">
        <li v-for="(finding, idx) in result.findings" :key="idx" class="finding-item">
          <el-tag :type="findingSeverityType(finding.severity)" size="small" effect="plain">
            {{ finding.severity || '提示' }}
          </el-tag>
          <span class="finding-text">{{ finding.text || finding }}</span>
        </li>
      </ul>
    </div>

    <!-- 风险点 -->
    <div class="result-section" v-if="result.risks && result.risks.length">
      <h4 class="section-title">
        <el-icon><Warning /></el-icon> 风险点
      </h4>
      <el-collapse>
        <el-collapse-item v-for="(risk, idx) in result.risks" :key="idx" :title="risk.title || `风险 ${idx + 1}`">
          <p>{{ risk.description || risk }}</p>
          <div v-if="risk.suggestion" class="risk-suggestion">
            <strong>建议：</strong>{{ risk.suggestion }}
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>

    <!-- 建议 -->
    <div class="result-section" v-if="result.suggestions && result.suggestions.length">
      <h4 class="section-title">
        <el-icon><CircleCheck /></el-icon> 审计建议
      </h4>
      <div class="suggestions-grid">
        <div v-for="(suggestion, idx) in result.suggestions" :key="idx" class="suggestion-card">
          <el-icon><CircleCheck /></el-icon>
          <span>{{ suggestion }}</span>
        </div>
      </div>
    </div>

    <!-- 原始数据（可折叠） -->
    <div class="result-section raw-section" v-if="result.raw_data">
      <el-collapse>
        <el-collapse-item title="原始分析数据">
          <pre class="raw-data">{{ JSON.stringify(result.raw_data, null, 2) }}</pre>
        </el-collapse-item>
      </el-collapse>
    </div>

    <!-- 元信息 -->
    <div class="result-footer">
      <span class="meta-text" v-if="result.model">模型：{{ result.model }}</span>
      <span class="meta-text" v-if="result.timestamp">时间：{{ formatTime(result.timestamp) }}</span>
      <span class="meta-text" v-if="result.tokens">Token消耗：{{ result.tokens }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Warning, Document, Search, CircleCheck } from '@element-plus/icons-vue'

const props = defineProps({
  /** AI分析结果对象 */
  result: {
    type: Object,
    required: true
  },
  /** 功能类型（用于适配不同展示） */
  featureType: {
    type: String,
    default: ''
  }
})

/** 风险等级 */
const riskLevel = computed(() => props.result.risk_level || props.result.riskLevel || 'none')

/** 风险等级文本 */
const riskLevelText = computed(() => {
  const map = {
    high: '高风险',
    medium: '中风险',
    low: '低风险',
    none: '无风险'
  }
  return map[riskLevel.value] || '未评估'
})

/** 发现严重程度 → 标签类型 */
function findingSeverityType(severity) {
  const map = {
    '严重': 'danger',
    '重要': 'warning',
    '一般': 'info',
    '提示': 'info',
    'high': 'danger',
    'medium': 'warning',
    'low': 'info'
  }
  return map[severity] || 'info'
}

/** 格式化时间 */
function formatTime(timestamp) {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return date.toLocaleString('zh-CN')
}
</script>

<style scoped>
.ai-analysis-result {
  padding: 4px 0;
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.risk-high { background: #fef0f0; }
.risk-medium { background: #fdf6ec; }
.risk-low { background: #f0f9eb; }
.risk-none { background: #f4f4f5; }

.risk-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  font-size: 15px;
}

.risk-high .risk-badge { color: #f56c6c; }
.risk-medium .risk-badge { color: #e6a23c; }
.risk-low .risk-badge { color: #67c23a; }
.risk-none .risk-badge { color: #909399; }

.confidence {
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.result-section {
  margin-bottom: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--el-border-color-lighter);
}

.section-content {
  font-size: 14px;
  line-height: 1.7;
  color: var(--el-text-color-regular);
  margin: 0;
}

.findings-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.finding-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px dashed var(--el-border-color-lighter);
}

.finding-item:last-child {
  border-bottom: none;
}

.finding-text {
  font-size: 14px;
  line-height: 1.5;
}

.risk-suggestion {
  margin-top: 8px;
  padding: 8px 12px;
  background: #f0f9eb;
  border-radius: 4px;
  font-size: 13px;
}

.suggestions-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.suggestion-card {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 12px;
  background: #f4f4f5;
  border-radius: 6px;
  font-size: 13px;
  line-height: 1.5;
}

.suggestion-card .el-icon {
  color: #67c23a;
  flex-shrink: 0;
  margin-top: 2px;
}

.raw-data {
  font-size: 12px;
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
  max-height: 300px;
}

.result-footer {
  display: flex;
  gap: 16px;
  padding-top: 12px;
  border-top: 1px solid var(--el-border-color-lighter);
  margin-top: 8px;
}

.meta-text {
  font-size: 12px;
  color: var(--el-text-color-placeholder);
}
</style>
