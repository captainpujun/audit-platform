<template>
  <div class="alert-bell">
    <el-popover placement="bottom-end" :width="360" trigger="click" @show="fetchNotifications">
      <template #reference>
        <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99">
          <el-button :icon="Bell" circle />
        </el-badge>
      </template>

      <!-- 通知面板 -->
      <div class="notification-panel">
        <div class="panel-header">
          <span class="panel-title">消息通知</span>
          <el-button
            v-if="notifications.length > 0"
            type="primary" link size="small"
            @click="handleMarkAllRead"
          >全部已读</el-button>
        </div>

        <div v-if="notifications.length === 0" class="empty-state">
          <el-icon :size="32" color="#c0c4cc"><Bell /></el-icon>
          <p>暂无未读通知</p>
        </div>

        <div v-else class="notification-list">
          <div
            v-for="item in notifications"
            :key="item.id"
            class="notification-item"
            :class="{ unread: item.is_read === 0 }"
            @click="handleRead(item)"
          >
            <div class="item-dot" v-if="item.is_read === 0" />
            <div class="item-content">
              <div class="item-title">告警通知 #{{ item.alert_id }}</div>
              <div class="item-time">{{ formatTime(item.created_at) }}</div>
            </div>
          </div>
        </div>

        <div v-if="notifications.length > 0" class="panel-footer">
          <el-button type="primary" link @click="goToAlertCenter">查看全部告警</el-button>
        </div>
      </div>
    </el-popover>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { Bell } from '@element-plus/icons-vue'
import { getNotifications, getUnreadCount, markRead, markAllRead } from '@/api/alert'

const router = useRouter()
const unreadCount = ref(0)
const notifications = ref([])
let pollTimer = null

// 获取未读数量
async function fetchUnreadCount() {
  try {
    const res = await getUnreadCount()
    const data = res.data?.data || res.data
    unreadCount.value = data?.unread_count || 0
  } catch { /* ignore */ }
}

// 获取通知列表
async function fetchNotifications() {
  try {
    const res = await getNotifications({ page: 1, page_size: 10, is_read: 0 })
    const data = res.data?.data || res.data
    notifications.value = data?.data || data || []
  } catch { /* ignore */ }
}

// 标记单条已读
async function handleRead(item) {
  if (item.is_read === 0) {
    try {
      await markRead(item.id)
      item.is_read = 1
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    } catch { /* ignore */ }
  }
}

// 全部已读
async function handleMarkAllRead() {
  try {
    await markAllRead()
    notifications.value = []
    unreadCount.value = 0
  } catch { /* ignore */ }
}

// 跳转告警中心
function goToAlertCenter() {
  router.push('/alert/records')
}

// 时间格式化
function formatTime(t) {
  if (!t) return ''
  const d = new Date(t)
  const now = new Date()
  const diff = now - d
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return t.replace('T', ' ').substring(0, 16)
}

// 轮询未读数
onMounted(() => {
  fetchUnreadCount()
  pollTimer = setInterval(fetchUnreadCount, 60000) // 每分钟刷新
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

<style scoped>
.notification-panel { margin: -12px; }
.panel-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 16px; border-bottom: 1px solid #ebeef5;
}
.panel-title { font-size: 15px; font-weight: 600; color: #303133; }
.empty-state {
  display: flex; flex-direction: column; align-items: center;
  padding: 32px 0; color: #c0c4cc;
}
.empty-state p { margin-top: 8px; font-size: 13px; }
.notification-list { max-height: 320px; overflow-y: auto; }
.notification-item {
  display: flex; align-items: center; gap: 10px;
  padding: 12px 16px; cursor: pointer; transition: background 0.2s;
}
.notification-item:hover { background: #f5f7fa; }
.notification-item.unread { background: #ecf5ff; }
.item-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: #409eff; flex-shrink: 0;
}
.item-content { flex: 1; min-width: 0; }
.item-title { font-size: 13px; color: #303133; }
.item-time { font-size: 12px; color: #909399; margin-top: 2px; }
.panel-footer {
  text-align: center; padding: 8px;
  border-top: 1px solid #ebeef5;
}
</style>
