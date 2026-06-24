<template>
  <div class="ai-chat">
    <el-row :gutter="16" class="chat-container">
      <!-- 左侧对话列表 -->
      <el-col :span="6">
        <el-card shadow="never" class="conversation-card">
          <template #header>
            <div class="card-header">
              <span>对话列表</span>
              <el-button type="primary" link size="small" @click="handleNewChat">
                <el-icon><Plus /></el-icon>
                新对话
              </el-button>
            </div>
          </template>
          <div class="conversation-list" v-loading="convLoading">
            <div
              v-for="conv in conversations"
              :key="conv.id"
              class="conversation-item"
              :class="{ active: conv.id === currentConvId }"
              @click="switchConversation(conv.id)"
            >
              <div class="conv-title">{{ conv.conversation_title || '新对话' }}</div>
              <div class="conv-meta">
                <span class="conv-count">{{ conv.message_count || 0 }}条消息</span>
                <span class="conv-time">{{ formatTime(conv.updated_at || conv.created_at) }}</span>
              </div>
              <el-button
                class="conv-delete"
                type="danger"
                link
                size="small"
                @click.stop="handleDeleteConv(conv.id)"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-empty v-if="!convLoading && !conversations.length" description="暂无对话" :image-size="60" />
          </div>
        </el-card>
      </el-col>

      <!-- 右侧对话区 -->
      <el-col :span="18">
        <el-card shadow="never" class="chat-card">
          <template #header>
            <div class="card-header">
              <span>{{ currentConvTitle }}</span>
              <el-select v-model="currentModel" size="small" style="width: 180px">
                <el-option
                  v-for="m in availableModels"
                  :key="m"
                  :label="m"
                  :value="m"
                />
              </el-select>
            </div>
          </template>

          <!-- 消息列表 -->
          <div class="message-list" ref="messageListRef">
            <div v-for="msg in messages" :key="msg.id" class="message-item" :class="msg.role">
              <div class="message-avatar">
                <el-avatar :size="36" v-if="msg.role === 'user'">我</el-avatar>
                <el-avatar :size="36" style="background: #409eff" v-else>
                  <el-icon><MagicStick /></el-icon>
                </el-avatar>
              </div>
              <div class="message-content">
                <div class="message-text" v-html="renderMarkdown(msg.content)"></div>
                <div class="message-time">{{ formatMsgTime(msg.created_at) }}</div>
              </div>
            </div>
            <div v-if="isLoading" class="message-item assistant">
              <div class="message-avatar">
                <el-avatar :size="36" style="background: #409eff">
                  <el-icon><MagicStick /></el-icon>
                </el-avatar>
              </div>
              <div class="message-content">
                <div class="typing-indicator">
                  <span></span><span></span><span></span>
                </div>
              </div>
            </div>
            <el-empty v-if="!messages.length && !isLoading" description="开始新的对话吧" :image-size="80" />
          </div>

          <!-- 快捷提示 -->
          <div class="quick-prompts" v-if="!messages.length && !currentConvId">
            <div v-for="prompt in quickPrompts" :key="prompt" class="prompt-item" @click="sendMessage(prompt)">
              {{ prompt }}
            </div>
          </div>

          <!-- 输入区 -->
          <div class="input-area">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="3"
              placeholder="输入消息... (Enter发送，Shift+Enter换行)"
              resize="none"
              @keydown.enter.exact.prevent="sendMessage()"
            />
            <div class="input-actions">
              <div class="input-info">
                <el-text v-if="currentConvId" type="info" size="small">
                  对话ID: {{ currentConvId }} | 模型: {{ currentModel }}
                </el-text>
              </div>
              <el-button type="primary" :loading="isLoading" @click="sendMessage()">
                <el-icon><Promotion /></el-icon>
                发送
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { aiChat, getConversations, getConversationMessages, deleteConversation } from '@/api/ai'

// ========== 状态 ==========
const currentConvId = ref(null)
const inputMessage = ref('')
const isLoading = ref(false)
const convLoading = ref(false)
const messageListRef = ref(null)

const conversations = ref([])
const messages = ref([])

// 模型列表
const availableModels = ref(['gpt-4o', 'gpt-4o-mini', 'claude-3-5-sonnet-20241022', 'qwen2.5:14b'])
const currentModel = ref('gpt-4o')

// 尝试从后端加载模型列表
async function loadModels() {
  try {
    const res = await import('@/api/ai').then(m => m.getModels ? m.getModels() : null)
    if (res && res.data && res.data.models) {
      const models = res.data.models
      if (typeof models === 'object' && !Array.isArray(models)) {
        // {openai: ["gpt-4o"], claude: [...]} 格式
        const flat = Object.values(models).flat()
        if (flat.length) availableModels.value = flat
      } else if (Array.isArray(models) && models.length) {
        availableModels.value = models
      }
    }
  } catch {
    // 使用默认模型列表
  }
}

const currentConvTitle = computed(() => {
  if (!currentConvId.value) return 'AI审计助手'
  const conv = conversations.value.find(c => c.id === currentConvId.value)
  return conv?.conversation_title || 'AI审计助手'
})

const quickPrompts = [
  '帮我分析这个科目的审计风险',
  '生成审计底稿模板',
  '总结近期发现的审计问题',
  '推荐下一步审计程序',
]

// ========== 生命周期 ==========
onMounted(async () => {
  loadModels()
  await loadConversations()
})

// ========== 对话列表 ==========
async function loadConversations() {
  convLoading.value = true
  try {
    const res = await getConversations({ page: 1, page_size: 50 })
    if (res && res.data) {
      conversations.value = Array.isArray(res.data) ? res.data : (res.data.items || [])
    }
  } catch (e) {
    console.error('加载对话列表失败:', e)
  } finally {
    convLoading.value = false
  }
}

async function switchConversation(id) {
  if (currentConvId.value === id) return
  currentConvId.value = id
  messages.value = []
  await loadMessages(id)
}

async function loadMessages(convId) {
  try {
    const res = await getConversationMessages(convId)
    if (res && res.data) {
      messages.value = Array.isArray(res.data) ? res.data : []
    }
    scrollToBottom()
  } catch (e) {
    console.error('加载消息失败:', e)
    ElMessage.error('加载对话消息失败')
  }
}

function handleNewChat() {
  currentConvId.value = null
  messages.value = []
  inputMessage.value = ''
}

async function handleDeleteConv(id) {
  try {
    await ElMessageBox.confirm('确定删除此对话？', '提示', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await deleteConversation(id)
    conversations.value = conversations.value.filter(c => c.id !== id)
    if (currentConvId.value === id) {
      currentConvId.value = null
      messages.value = []
    }
    ElMessage.success('对话已删除')
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除对话失败')
    }
  }
}

// ========== 发送消息 ==========
async function sendMessage(text) {
  const content = text || inputMessage.value.trim()
  if (!content || isLoading.value) return

  // 立即显示用户消息
  const userMsg = {
    id: `temp-${Date.now()}`,
    role: 'user',
    content,
    created_at: new Date().toISOString(),
  }
  messages.value.push(userMsg)
  inputMessage.value = ''
  isLoading.value = true

  await nextTick()
  scrollToBottom()

  try {
    const res = await aiChat(content, currentConvId.value, null, currentModel.value)

    if (res && res.data) {
      const { conversation_id, message, model, tokens_used } = res.data

      // 更新当前对话ID（新对话时）
      if (!currentConvId.value && conversation_id) {
        currentConvId.value = conversation_id
      }

      // 添加AI回复
      messages.value.push({
        id: `ai-${Date.now()}`,
        role: 'assistant',
        content: message,
        tokens_used,
        model_code: model,
        created_at: new Date().toISOString(),
      })

      // 刷新对话列表
      await loadConversations()
    } else {
      throw new Error('AI返回数据格式异常')
    }
  } catch (e) {
    console.error('AI对话失败:', e)
    const errMsg = e?.response?.data?.message || e?.message || 'AI对话失败，请稍后重试'
    messages.value.push({
      id: `err-${Date.now()}`,
      role: 'assistant',
      content: `**错误**: ${errMsg}\n\n请检查AI网关是否正常运行，或联系管理员。`,
      created_at: new Date().toISOString(),
    })
    ElMessage.error(errMsg)
  } finally {
    isLoading.value = false
    await nextTick()
    scrollToBottom()
  }
}

// ========== 工具函数 ==========
function scrollToBottom() {
  if (messageListRef.value) {
    messageListRef.value.scrollTop = messageListRef.value.scrollHeight
  }
}

function formatTime(isoStr) {
  if (!isoStr) return ''
  try {
    const d = new Date(isoStr)
    const now = new Date()
    const diff = now - d
    if (diff < 60000) return '刚刚'
    if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
    if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`
    return d.toLocaleDateString('zh-CN')
  } catch {
    return isoStr
  }
}

function formatMsgTime(isoStr) {
  if (!isoStr) return ''
  try {
    return new Date(isoStr).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

function renderMarkdown(text) {
  if (!text) return ''
  // 简单Markdown渲染：加粗、换行、列表
  let html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/`(.+?)`/g, '<code>$1</code>')
    .replace(/^### (.+)$/gm, '<h4>$1</h4>')
    .replace(/^## (.+)$/gm, '<h3>$1</h3>')
    .replace(/^# (.+)$/gm, '<h2>$1</h2>')
    .replace(/^[-*] (.+)$/gm, '<li>$1</li>')
    .replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
    .replace(/\n/g, '<br>')
  // 包裹连续li
  html = html.replace(/((?:<li>.*?<\/li><br>?)+)/g, '<ul>$1</ul>')
  html = html.replace(/<ul>(.*?)<\/ul>/g, (match) => match.replace(/<br>/g, ''))
  return html
}
</script>

<style scoped>
.ai-chat { height: calc(100vh - 120px); }
.chat-container { height: 100%; }
.chat-container .el-col { height: 100%; }

.conversation-card { height: 100%; display: flex; flex-direction: column; }
.conversation-card :deep(.el-card__body) { flex: 1; overflow-y: auto; padding: 0; }

.conversation-list { padding: 8px; }
.conversation-item {
  padding: 12px; border-radius: 6px; cursor: pointer; margin-bottom: 4px;
  position: relative; transition: background 0.2s;
}
.conversation-item:hover { background: #f5f7fa; }
.conversation-item.active { background: #ecf5ff; }
.conv-title { font-size: 13px; color: #303133; margin-bottom: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.conv-meta { display: flex; justify-content: space-between; align-items: center; }
.conv-count { font-size: 11px; color: #909399; }
.conv-time { font-size: 11px; color: #c0c4cc; }
.conv-delete { position: absolute; right: 8px; top: 8px; opacity: 0; transition: opacity 0.2s; }
.conversation-item:hover .conv-delete { opacity: 1; }

.chat-card { height: 100%; display: flex; flex-direction: column; }
.chat-card :deep(.el-card__body) { flex: 1; display: flex; flex-direction: column; overflow: hidden; padding: 0; }

.card-header { display: flex; justify-content: space-between; align-items: center; }

.message-list { flex: 1; overflow-y: auto; padding: 20px; }

.message-item { display: flex; gap: 12px; margin-bottom: 20px; }
.message-item.user { flex-direction: row-reverse; }
.message-item.user .message-content { align-items: flex-end; }
.message-item.user .message-text { background: #ecf5ff; }

.message-content { display: flex; flex-direction: column; max-width: 70%; }
.message-text {
  background: #f5f7fa; padding: 12px 16px; border-radius: 8px;
  font-size: 14px; line-height: 1.6; white-space: pre-wrap;
  word-break: break-word;
}
.message-text :deep(h2), .message-text :deep(h3), .message-text :deep(h4) {
  margin: 8px 0 4px; color: #303133;
}
.message-text :deep(ul) { padding-left: 20px; margin: 4px 0; }
.message-text :deep(li) { margin: 2px 0; }
.message-text :deep(code) {
  background: #e8e8e8; padding: 1px 4px; border-radius: 3px; font-size: 13px;
}
.message-text :deep(strong) { color: #303133; }
.message-time { font-size: 11px; color: #c0c4cc; margin-top: 4px; }

.typing-indicator { display: flex; gap: 4px; padding: 12px 16px; background: #f5f7fa; border-radius: 8px; }
.typing-indicator span { width: 8px; height: 8px; background: #c0c4cc; border-radius: 50%; animation: bounce 1.4s infinite both; }
.typing-indicator span:nth-child(2) { animation-delay: 0.16s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.32s; }
@keyframes bounce { 0%, 80%, 100% { transform: scale(0); } 40% { transform: scale(1); } }

.quick-prompts { display: flex; flex-wrap: wrap; gap: 8px; padding: 16px 20px; }
.prompt-item { padding: 8px 16px; background: #f5f7fa; border-radius: 16px; font-size: 13px; color: #606266; cursor: pointer; transition: all 0.2s; }
.prompt-item:hover { background: #ecf5ff; color: #409eff; }

.input-area { border-top: 1px solid #e6e6e6; padding: 16px 20px; }
.input-actions { display: flex; justify-content: space-between; align-items: center; margin-top: 8px; }
.input-info { flex: 1; }
</style>
