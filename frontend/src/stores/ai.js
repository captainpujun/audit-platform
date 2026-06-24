/**
 * 智审慧计 - AI状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { chatCompletion, createConversation, getModels } from '@/api/ai'

export const useAIStore = defineStore('ai', () => {
  // 状态
  const currentModel = ref('gpt-4o')
  const availableModels = ref([])
  const conversations = ref([])
  const currentConversationId = ref(null)
  const messages = ref([])
  const isLoading = ref(false)
  const isStreaming = ref(false)
  const usageStats = ref({
    totalCalls: 0,
    totalTokens: 0,
    totalCost: 0,
  })

  // 计算属性
  const currentConversation = computed(() =>
    conversations.value.find((c) => c.id === currentConversationId.value)
  )

  // 获取可用模型
  async function fetchModels() {
    try {
      const res = await getModels()
      availableModels.value = res.data?.models || []
    } catch (error) {
      console.error('获取模型列表失败:', error)
    }
  }

  // 创建对话
  async function startConversation(systemPrompt = null) {
    try {
      const res = await createConversation({ system_prompt: systemPrompt })
      const conv = {
        id: res.data.conversation_id,
        title: '新对话',
        createdAt: new Date(),
        messages: [],
      }
      conversations.value.unshift(conv)
      currentConversationId.value = conv.id
      messages.value = []
      return conv
    } catch (error) {
      throw error
    }
  }

  // 发送消息
  async function sendMessage(content) {
    if (!content.trim()) return

    // 添加用户消息
    const userMessage = {
      role: 'user',
      content,
      timestamp: new Date(),
    }
    messages.value.push(userMessage)

    // 更新对话标题
    if (currentConversation.value && messages.value.length === 1) {
      currentConversation.value.title = content.slice(0, 50)
    }

    isLoading.value = true

    try {
      const res = await chatCompletion({
        model: currentModel.value,
        messages: messages.value.map((m) => ({
          role: m.role,
          content: m.content,
        })),
        conversation_id: currentConversationId.value,
      })

      const assistantMessage = {
        role: 'assistant',
        content: res.data.choices[0].message.content,
        timestamp: new Date(),
        model: res.data.model,
        usage: res.data.usage,
      }
      messages.value.push(assistantMessage)

      // 更新使用统计
      if (res.data.usage) {
        usageStats.value.totalCalls++
        usageStats.value.totalTokens += res.data.usage.total_tokens
      }

      return assistantMessage
    } catch (error) {
      // 添加错误消息
      const errorMessage = {
        role: 'assistant',
        content: `抱歉，发生了错误: ${error.message}`,
        timestamp: new Date(),
        isError: true,
      }
      messages.value.push(errorMessage)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 切换对话
  function switchConversation(conversationId) {
    currentConversationId.value = conversationId
    const conv = conversations.value.find((c) => c.id === conversationId)
    messages.value = conv?.messages || []
  }

  // 删除对话
  function deleteConversation(conversationId) {
    const index = conversations.value.findIndex((c) => c.id === conversationId)
    if (index !== -1) {
      conversations.value.splice(index, 1)
      if (currentConversationId.value === conversationId) {
        currentConversationId.value = conversations.value[0]?.id || null
        messages.value = []
      }
    }
  }

  // 清空当前对话
  function clearCurrentChat() {
    messages.value = []
  }

  // 设置模型
  function setModel(model) {
    currentModel.value = model
  }

  return {
    currentModel,
    availableModels,
    conversations,
    currentConversationId,
    messages,
    isLoading,
    isStreaming,
    usageStats,
    currentConversation,
    fetchModels,
    startConversation,
    sendMessage,
    switchConversation,
    deleteConversation,
    clearCurrentChat,
    setModel,
  }
})
