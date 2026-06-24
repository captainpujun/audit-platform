/**
 * AI功能组合式函数
 * 封装AI分析、对话等通用逻辑
 */
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useAIStore } from '@/stores/ai'
import { aiApi } from '@/api/ai'

/**
 * AI分析 composable
 * @param {Object} options - 配置选项
 * @returns {Object} AI分析状态和方法
 */
export function useAI(options = {}) {
  const aiStore = useAIStore()

  const loading = ref(false)
  const result = ref(null)
  const error = ref(null)
  const progress = ref(0)

  /** AI是否可用 */
  const isAvailable = computed(() => aiStore.isProviderHealthy)

  /** 当前选择的模型 */
  const currentModel = computed(() => aiStore.currentModel)

  /**
   * 执行AI分析
   * @param {Object} params - 分析参数
   * @param {string} params.feature_type - 功能类型
   * @param {string|number} params.biz_id - 业务ID
   * @param {string} params.biz_type - 业务类型
   * @param {Object} params.context - 额外上下文
   * @returns {Promise<Object>} 分析结果
   */
  async function analyze(params) {
    if (loading.value) return null

    loading.value = true
    error.value = null
    result.value = null
    progress.value = 0

    try {
      // 模拟进度
      const progressTimer = setInterval(() => {
        if (progress.value < 90) {
          progress.value += Math.random() * 15
        }
      }, 500)

      const response = await aiApi.analyze({
        ...params,
        model: options.model || currentModel.value
      })

      clearInterval(progressTimer)
      progress.value = 100

      result.value = response.data || response
      return result.value
    } catch (err) {
      error.value = err
      ElMessage.error(err.message || 'AI分析失败')
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * 发送AI对话消息
   * @param {string} message - 消息内容
   * @param {Object} context - 上下文
   * @returns {Promise<string>} AI回复
   */
  async function chat(message, context = {}) {
    if (loading.value) return null

    loading.value = true
    error.value = null

    try {
      const response = await aiApi.chat({
        message,
        context,
        model: options.model || currentModel.value
      })
      return response.data?.reply || response.reply || ''
    } catch (err) {
      error.value = err
      ElMessage.error(err.message || 'AI对话失败')
      throw err
    } finally {
      loading.value = false
    }
  }

  /**
   * 清除结果
   */
  function clearResult() {
    result.value = null
    error.value = null
    progress.value = 0
  }

  return {
    loading,
    result,
    error,
    progress,
    isAvailable,
    currentModel,
    analyze,
    chat,
    clearResult
  }
}
