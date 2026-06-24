<template>
  <div class="dashboard">
    <!-- 顶部统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6" v-for="card in statCards" :key="card.title">
        <el-card shadow="hover" class="stat-card" :body-style="{ padding: '20px' }">
          <div class="stat-card-content">
            <div class="stat-info">
              <div class="stat-title">{{ card.title }}</div>
              <div class="stat-value">{{ card.value }}</div>
              <div class="stat-change" :class="card.trend">
                <el-icon v-if="card.trend === 'up'"><Top /></el-icon>
                <el-icon v-else-if="card.trend === 'down'"><Bottom /></el-icon>
                <span>{{ card.change }}</span>
              </div>
            </div>
            <div class="stat-icon" :style="{ backgroundColor: card.bgColor }">
              <el-icon :size="28" :color="card.color">
                <component :is="card.icon" />
              </el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 中部图表区 -->
    <el-row :gutter="20" class="chart-row">
      <!-- 审计项目进度 -->
      <el-col :span="14">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最近项目</span>
              <el-link type="primary" :underline="false" @click="$router.push('/audit-project/list')">全部项目</el-link>
            </div>
          </template>
          <div class="chart-placeholder">
            <div v-if="recentProjects.length === 0" class="empty-tip">暂无项目数据</div>
            <div v-else class="chart-bars">
              <div v-for="(item, index) in recentProjects" :key="index" class="chart-bar-group">
                <div class="bar-label">{{ item.project_name }}</div>
                <div class="bar-track">
                  <div class="bar-fill" :style="{ width: getProjectProgress(item) + '%', backgroundColor: getStatusColor(item.project_status) }"></div>
                </div>
                <div class="bar-value">{{ item.status_text }}</div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 风险等级分布 -->
      <el-col :span="10">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>风险等级分布</span>
              <el-link type="primary" :underline="false" @click="$router.push('/audit-rectification/misstatements')">查看详情</el-link>
            </div>
          </template>
          <div v-if="riskData.by_type && Object.keys(riskData.by_type).length > 0" class="risk-distribution">
            <div v-for="(count, type) in riskData.by_type" :key="type" class="risk-item">
              <div class="risk-header">
                <el-tag :type="getRiskTagType(type)" size="small">{{ getRiskLabel(type) }}</el-tag>
                <span class="risk-count">{{ count }}项</span>
              </div>
              <el-progress
                :percentage="getRiskPercentage(count)"
                :color="getRiskColor(type)"
                :show-text="false"
                :stroke-width="8"
              />
            </div>
          </div>
          <div v-else class="empty-tip">暂无风险数据</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 下部信息区 -->
    <el-row :gutter="20" class="info-row">
      <!-- 待办事项 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>待办事项</span>
              <el-badge :value="pendingItems.length" :max="99" type="danger">
                <el-link type="primary" :underline="false">全部</el-link>
              </el-badge>
            </div>
          </template>
          <div v-if="pendingItems.length > 0" class="todo-list">
            <div v-for="todo in pendingItems" :key="todo.id" class="todo-item" @click="handleTodoClick(todo)">
              <div class="todo-content">
                <el-tag :type="getPriorityType(todo.priority)" size="small" class="todo-tag">
                  {{ todo.type === 'misstatement' ? '错报' : '底稿' }}
                </el-tag>
                <span class="todo-text">{{ todo.title }}</span>
              </div>
              <div class="todo-meta">
                <span class="todo-deadline">{{ todo.deadline || '待定' }}</span>
                <el-icon><ArrowRight /></el-icon>
              </div>
            </div>
          </div>
          <div v-else class="empty-tip">暂无待办事项</div>
        </el-card>
      </el-col>

      <!-- AI分析动态 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>
                <el-icon><MagicStick /></el-icon>
                AI分析动态
              </span>
              <el-link type="primary" :underline="false" @click="$router.push('/ai/tasks')">更多</el-link>
            </div>
          </template>
          <div v-if="aiActivities.length > 0" class="ai-feed">
            <div v-for="item in aiActivities" :key="item.id" class="ai-feed-item">
              <div class="ai-feed-icon" :style="{ backgroundColor: getAiStatusBg(item.status) }">
                <el-icon :color="getAiStatusColor(item.status)"><component :is="getAiIcon(item.task_type)" /></el-icon>
              </div>
              <div class="ai-feed-content">
                <div class="ai-feed-title">{{ item.task_name }}</div>
                <div class="ai-feed-desc">{{ item.result_summary || item.status_text }}</div>
                <div class="ai-feed-time">{{ item.created_at }}</div>
              </div>
            </div>
          </div>
          <div v-else class="empty-tip">暂无AI分析记录</div>
        </el-card>
      </el-col>

      <!-- 快捷操作 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <div v-for="action in quickActions" :key="action.label" class="action-item" @click="handleAction(action)">
              <div class="action-icon" :style="{ backgroundColor: action.bgColor }">
                <el-icon :size="24" :color="action.color"><component :is="action.icon" /></el-icon>
              </div>
              <span class="action-label">{{ action.label }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getDashboardStats, getRecentProjects, getRiskDistribution, getPendingItems, getAiActivities } from '@/api/dashboard'

const router = useRouter()
const loading = ref(false)

// 统计数据
const stats = ref({
  project_total: 0,
  project_active: 0,
  project_completed: 0,
  workpaper_total: 0,
  workpaper_pending: 0,
  misstatement_open: 0,
  misstatement_total: 0,
  alert_active: 0,
  completion_rate: 0,
})

// 统计卡片
const statCards = computed(() => [
  {
    title: '进行中的项目',
    value: stats.value.project_active,
    change: `共${stats.value.project_total}个项目`,
    trend: stats.value.project_active > 0 ? 'up' : 'down',
    icon: 'Folder',
    color: '#409eff',
    bgColor: 'rgba(64, 158, 255, 0.1)',
  },
  {
    title: '待处理底稿',
    value: stats.value.workpaper_pending,
    change: `共${stats.value.workpaper_total}份底稿`,
    trend: stats.value.workpaper_pending > 0 ? 'up' : 'down',
    icon: 'Document',
    color: '#e6a23c',
    bgColor: 'rgba(230, 162, 60, 0.1)',
  },
  {
    title: '待整改错报',
    value: stats.value.misstatement_open,
    change: `共${stats.value.misstatement_total}条错报`,
    trend: stats.value.misstatement_open > 0 ? 'up' : 'down',
    icon: 'Warning',
    color: '#f56c6c',
    bgColor: 'rgba(245, 108, 108, 0.1)',
  },
  {
    title: '活跃告警',
    value: stats.value.alert_active,
    change: `完成率${stats.value.completion_rate}%`,
    trend: stats.value.alert_active > 0 ? 'up' : 'down',
    icon: 'Bell',
    color: '#67c23a',
    bgColor: 'rgba(103, 194, 58, 0.1)',
  },
])

// 最近项目
const recentProjects = ref([])

// 风险分布
const riskData = ref({ by_type: {}, by_status: {} })

// 待办事项
const pendingItems = ref([])

// AI动态
const aiActivities = ref([])

// 快捷操作
const quickActions = ref([
  { label: '新建项目', icon: 'FolderAdd', color: '#409eff', bgColor: 'rgba(64, 158, 255, 0.1)', route: '/audit-project/list' },
  { label: '上传资料', icon: 'Upload', color: '#67c23a', bgColor: 'rgba(103, 194, 58, 0.1)', route: '/audit-material/attachment' },
  { label: '新建底稿', icon: 'EditPen', color: '#e6a23c', bgColor: 'rgba(230, 162, 60, 0.1)', route: '/audit-workpaper/list' },
  { label: 'AI对话', icon: 'MagicStick', color: '#9b59b6', bgColor: 'rgba(155, 89, 182, 0.1)', route: '/ai/chat' },
  { label: '风险评估', icon: 'Warning', color: '#f56c6c', bgColor: 'rgba(245, 108, 108, 0.1)', route: '/audit-project/risk-assessment' },
  { label: '错报台账', icon: 'Notebook', color: '#909399', bgColor: 'rgba(144, 147, 153, 0.1)', route: '/audit-rectification/misstatements' },
])

// 获取项目进度百分比
function getProjectProgress(project) {
  const statusProgress = { 1: 10, 2: 50, 3: 80, 4: 100, 5: 100 }
  return statusProgress[project.project_status] || 0
}

// 获取状态颜色
function getStatusColor(status) {
  const colors = { 1: '#909399', 2: '#409eff', 3: '#e6a23c', 4: '#67c23a', 5: '#909399' }
  return colors[status] || '#909399'
}

// 获取风险标签类型
function getRiskTagType(type) {
  const types = { material: 'danger', significant: 'warning', immaterial: 'success' }
  return types[type] || 'info'
}

// 获取风险标签文字
function getRiskLabel(type) {
  const labels = { material: '重大错报', significant: '重要错报', immaterial: '不重大错报' }
  return labels[type] || type
}

// 获取风险颜色
function getRiskColor(type) {
  const colors = { material: '#f56c6c', significant: '#e6a23c', immaterial: '#67c23a' }
  return colors[type] || '#909399'
}

// 获取风险百分比
function getRiskPercentage(count) {
  const total = Object.values(riskData.value.by_type).reduce((a, b) => a + b, 0)
  return total > 0 ? Math.round(count / total * 100) : 0
}

// 获取优先级类型
function getPriorityType(priority) {
  const types = { high: 'danger', medium: 'warning', low: 'info' }
  return types[priority] || 'info'
}

// AI状态背景色
function getAiStatusBg(status) {
  const bgs = { 0: 'rgba(144, 147, 153, 0.1)', 1: 'rgba(64, 158, 255, 0.1)', 2: 'rgba(103, 194, 58, 0.1)', 3: 'rgba(245, 108, 108, 0.1)' }
  return bgs[status] || 'rgba(144, 147, 153, 0.1)'
}

// AI状态颜色
function getAiStatusColor(status) {
  const colors = { 0: '#909399', 1: '#409eff', 2: '#67c23a', 3: '#f56c6c' }
  return colors[status] || '#909399'
}

// AI图标
function getAiIcon(taskType) {
  const icons = {
    voucher_scan: 'Document',
    risk_identify: 'Warning',
    sampling: 'Finished',
    workpaper_gen: 'EditPen',
    compliance_check: 'CircleCheck',
    anomaly_detect: 'DataAnalysis',
  }
  return icons[taskType] || 'MagicStick'
}

// 加载数据
async function loadDashboardData() {
  loading.value = true
  try {
    // 并行加载所有数据
    const [statsRes, projectsRes, riskRes, pendingRes, aiRes] = await Promise.allSettled([
      getDashboardStats(),
      getRecentProjects(5),
      getRiskDistribution(),
      getPendingItems(5),
      getAiActivities(5),
    ])

    // 处理统计数据
    if (statsRes.status === 'fulfilled' && statsRes.value?.data?.code === 200) {
      stats.value = statsRes.value.data.data
    }

    // 处理最近项目
    if (projectsRes.status === 'fulfilled' && projectsRes.value?.data?.code === 200) {
      recentProjects.value = projectsRes.value.data.data || []
    }

    // 处理风险分布
    if (riskRes.status === 'fulfilled' && riskRes.value?.data?.code === 200) {
      riskData.value = riskRes.value.data.data || { by_type: {}, by_status: {} }
    }

    // 处理待办事项
    if (pendingRes.status === 'fulfilled' && pendingRes.value?.data?.code === 200) {
      pendingItems.value = pendingRes.value.data.data || []
    }

    // 处理AI动态
    if (aiRes.status === 'fulfilled' && aiRes.value?.data?.code === 200) {
      aiActivities.value = aiRes.value.data.data || []
    }
  } catch (error) {
    console.error('加载工作台数据失败:', error)
    ElMessage.error('加载工作台数据失败')
  } finally {
    loading.value = false
  }
}

function handleTodoClick(todo) {
  if (todo.type === 'misstatement') {
    router.push('/audit-rectification/misstatements')
  } else if (todo.type === 'workpaper') {
    router.push('/audit-workpaper/list')
  }
}

function handleAction(action) {
  router.push(action.route)
}

onMounted(() => {
  loadDashboardData()
})
</script>

<style scoped>
.dashboard {
  min-height: 100%;
}

/* 统计卡片 */
.stat-cards {
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 8px;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-card-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 8px;
}

.stat-change {
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.stat-change.up {
  color: #f56c6c;
}

.stat-change.down {
  color: #67c23a;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 卡片头部 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 图表区 */
.chart-row {
  margin-bottom: 20px;
}

.chart-bars {
  padding: 10px 0;
}

.chart-bar-group {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.bar-label {
  width: 140px;
  font-size: 13px;
  color: #606266;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.bar-track {
  flex: 1;
  height: 20px;
  background: #f5f7fa;
  border-radius: 10px;
  overflow: hidden;
  margin: 0 12px;
}

.bar-fill {
  height: 100%;
  border-radius: 10px;
  transition: width 0.6s ease;
}

.bar-value {
  width: 60px;
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  text-align: right;
}

/* 风险分布 */
.risk-distribution {
  padding: 10px 0;
}

.risk-item {
  margin-bottom: 20px;
}

.risk-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.risk-count {
  font-size: 13px;
  color: #909399;
}

/* 待办事项 */
.todo-list {
  max-height: 300px;
  overflow-y: auto;
}

.todo-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background-color 0.2s;
}

.todo-item:hover {
  background-color: #f5f7fa;
  margin: 0 -20px;
  padding: 12px 20px;
}

.todo-item:last-child {
  border-bottom: none;
}

.todo-content {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 0;
}

.todo-tag {
  flex-shrink: 0;
}

.todo-text {
  font-size: 13px;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.todo-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  color: #909399;
  font-size: 12px;
}

/* AI动态 */
.ai-feed {
  max-height: 300px;
  overflow-y: auto;
}

.ai-feed-item {
  display: flex;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.ai-feed-item:last-child {
  border-bottom: none;
}

.ai-feed-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.ai-feed-content {
  flex: 1;
  min-width: 0;
}

.ai-feed-title {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.ai-feed-desc {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.ai-feed-time {
  font-size: 11px;
  color: #c0c4cc;
}

/* 快捷操作 */
.quick-actions {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-item:hover {
  background: #f5f7fa;
  transform: translateY(-2px);
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-label {
  font-size: 12px;
  color: #606266;
}

/* 空状态提示 */
.empty-tip {
  text-align: center;
  color: #909399;
  font-size: 14px;
  padding: 40px 0;
}

/* 信息区 */
.info-row {
  margin-bottom: 20px;
}
</style>
