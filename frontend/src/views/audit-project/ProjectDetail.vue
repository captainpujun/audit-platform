<template>
  <div class="project-detail" v-loading="loading">
    <!-- 顶部项目信息 -->
    <el-card shadow="never" class="info-card">
      <div class="project-header">
        <div class="header-left">
          <el-button text @click="router.push('/audit-project/list')">
            <el-icon><ArrowLeft /></el-icon>
            返回列表
          </el-button>
          <div class="project-title">
            <h2>{{ projectInfo.name }}</h2>
            <el-tag :type="statusTagType(projectInfo.status)" size="small">
              {{ statusMap[projectInfo.status] }}
            </el-tag>
          </div>
          <div class="project-meta">
            <span><el-icon><OfficeBuilding /></el-icon> {{ projectInfo.client_name }}</span>
            <span><el-icon><Document /></el-icon> {{ projectInfo.code }}</span>
            <span><el-icon><Calendar /></el-icon> {{ projectInfo.start_date }} ~ {{ projectInfo.end_date }}</span>
          </div>
        </div>
        <div class="header-right">
          <AIFeatureSlot feature-type="project_analysis" label="AI项目分析" :biz-id="projectId" biz-type="project" />
          <el-button type="primary" @click="handleEdit">
            <el-icon><Edit /></el-icon>
            编辑项目
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 内容标签页 -->
    <el-card shadow="never" class="content-card">
      <el-tabs v-model="activeTab">
        <!-- 项目概览 -->
        <el-tab-pane label="项目概览" name="overview">
          <el-row :gutter="20">
            <el-col :span="16">
              <!-- 基本信息 -->
              <el-card shadow="never" class="section-card">
                <template #header>基本信息</template>
                <el-descriptions :column="2" border>
                  <el-descriptions-item label="项目编号">{{ projectInfo.code }}</el-descriptions-item>
                  <el-descriptions-item label="审计类型">{{ auditTypeMap[projectInfo.audit_type] }}</el-descriptions-item>
                  <el-descriptions-item label="项目合伙人">{{ projectInfo.partner_name }}</el-descriptions-item>
                  <el-descriptions-item label="项目经理">{{ projectInfo.manager_name }}</el-descriptions-item>
                  <el-descriptions-item label="开始日期">{{ projectInfo.start_date }}</el-descriptions-item>
                  <el-descriptions-item label="截止日期">{{ projectInfo.end_date }}</el-descriptions-item>
                  <el-descriptions-item label="审计范围" :span="2">{{ projectInfo.scope || '暂无' }}</el-descriptions-item>
                  <el-descriptions-item label="备注" :span="2">{{ projectInfo.remark || '暂无' }}</el-descriptions-item>
                </el-descriptions>
              </el-card>

              <!-- 进度概览 -->
              <el-card shadow="never" class="section-card">
                <template #header>审计进度</template>
                <div class="progress-section">
                  <el-progress :percentage="projectInfo.progress || 0" :stroke-width="20" />
                  <div class="progress-steps">
                    <div v-for="step in progressSteps" :key="step.label" class="step-item" :class="{ active: step.active, completed: step.completed }">
                      <div class="step-dot"></div>
                      <div class="step-label">{{ step.label }}</div>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <!-- 团队成员 -->
              <el-card shadow="never" class="section-card">
                <template #header>
                  <div class="card-header">
                    <span>团队成员</span>
                    <el-button type="primary" link size="small" @click="showAddMember">添加</el-button>
                  </div>
                </template>
                <div class="member-list">
                  <div v-for="member in members" :key="member.id" class="member-item">
                    <el-avatar :size="36">{{ member.name?.charAt(0) }}</el-avatar>
                    <div class="member-info">
                      <div class="member-name">{{ member.name }}</div>
                      <div class="member-role">{{ member.role }}</div>
                    </div>
                  </div>
                </div>
              </el-card>

              <!-- AI风险评估 -->
              <el-card shadow="never" class="section-card">
                <template #header>AI风险评估</template>
                <div class="risk-summary">
                  <div class="risk-level">
                    <span class="label">整体风险</span>
                    <AIStatusBadge :level="projectInfo.ai_risk_level" :confidence="projectInfo.ai_confidence" />
                  </div>
                  <el-divider />
                  <div class="risk-items">
                    <div v-for="risk in riskItems" :key="risk.label" class="risk-item">
                      <span>{{ risk.label }}</span>
                      <el-tag :type="risk.tagType" size="small">{{ risk.value }}</el-tag>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 项目成员 -->
        <el-tab-pane label="项目成员" name="members">
          <div class="tab-header">
            <el-button type="primary" @click="showAddMember">
              <el-icon><Plus /></el-icon>
              添加成员
            </el-button>
          </div>
          <el-table :data="members" stripe>
            <el-table-column prop="name" label="姓名" width="120" />
            <el-table-column prop="role" label="角色" width="120" />
            <el-table-column prop="department" label="部门" width="150" />
            <el-table-column prop="phone" label="联系电话" width="140" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button type="danger" link size="small" @click="handleRemoveMember(row)">移除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 审计底稿 -->
        <el-tab-pane label="审计底稿" name="workpapers">
          <div class="tab-header">
            <el-button type="primary" @click="router.push('/audit-workpaper/list')">
              <el-icon><Plus /></el-icon>
              新建底稿
            </el-button>
          </div>
          <el-table :data="workpapers" stripe>
            <el-table-column prop="name" label="底稿名称" min-width="200">
              <template #default="{ row }">
                <el-link type="primary" @click="router.push(`/audit-workpaper/edit/${row.id}`)">{{ row.name }}</el-link>
              </template>
            </el-table-column>
            <el-table-column prop="type" label="类型" width="120" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'approved' ? 'success' : row.status === 'pending' ? 'warning' : 'info'" size="small">
                  {{ workpaperStatusMap[row.status] }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="author" label="编制人" width="100" />
            <el-table-column prop="reviewer" label="复核人" width="100" />
            <el-table-column prop="updated_at" label="最后更新" width="160" />
          </el-table>
        </el-tab-pane>

        <!-- 审计资料 -->
        <el-tab-pane label="审计资料" name="materials">
          <el-empty description="暂无审计资料" />
        </el-tab-pane>

        <!-- 整改事项 -->
        <el-tab-pane label="整改事项" name="rectifications">
          <el-empty description="暂无整改事项" />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getProjectDetail, getProjectMembers } from '@/api/project'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'
import AIStatusBadge from '@/components/common/AIStatusBadge.vue'

const router = useRouter()
const route = useRoute()
const projectId = route.params.id

const loading = ref(false)
const activeTab = ref('overview')

const statusMap = {
  not_started: '未开始',
  in_progress: '进行中',
  completed: '已完成',
  archived: '已归档',
}

const auditTypeMap = {
  annual: '年报审计',
  special: '专项审计',
  ipo: 'IPO审计',
  internal: '内控审计',
  liquidation: '清算审计',
}

const workpaperStatusMap = {
  draft: '草稿',
  pending: '待复核',
  approved: '已通过',
  rejected: '已退回',
}

// 项目信息
const projectInfo = reactive({
  id: projectId,
  code: '',
  name: '',
  client_name: '',
  audit_type: '',
  status: '',
  partner_name: '',
  manager_name: '',
  start_date: '',
  end_date: '',
  progress: 0,
  ai_risk_level: '',
  ai_confidence: 0,
  scope: '',
  remark: '',
})

// 进度步骤
const progressSteps = ref([])

// 成员列表
const members = ref([])

// 底稿列表
const workpapers = ref([])

// 风险项
const riskItems = ref([])

async function loadProjectDetail() {
  loading.value = true
  try {
    const res = await getProjectDetail(projectId)
    const data = res.data || res
    Object.assign(projectInfo, {
      id: data.id || projectId,
      code: data.code || '',
      name: data.name || '',
      client_name: data.client_name || '',
      audit_type: data.audit_type || '',
      status: data.status || '',
      partner_name: data.partner_name || '',
      manager_name: data.manager_name || '',
      start_date: data.start_date || '',
      end_date: data.end_date || '',
      progress: data.progress || 0,
      ai_risk_level: data.ai_risk_level || '',
      ai_confidence: data.ai_confidence || 0,
      scope: data.scope || '',
      remark: data.remark || '',
    })
    progressSteps.value = data.progress_steps || data.milestones || []
    workpapers.value = data.workpapers || []
    riskItems.value = (data.risk_items || data.risks || []).map(r => ({
      label: r.label || r.area || r.name,
      value: r.value || r.risk_level || '中',
      tagType: r.risk_level === 'high' ? 'danger' : r.risk_level === 'low' ? 'success' : 'warning',
    }))
  } catch (e) {
    console.error('获取项目详情失败:', e)
  } finally { loading.value = false }

  // 加载成员
  try {
    const mRes = await getProjectMembers(projectId)
    members.value = mRes.data || []
  } catch (e) {
    console.error('获取项目成员失败:', e)
  }
}

function statusTagType(status) {
  const map = { not_started: 'info', in_progress: 'primary', completed: 'success', archived: 'info' }
  return map[status] || ''
}

function handleEdit() {
  ElMessage.info('编辑功能开发中')
}

function showAddMember() {
  ElMessage.info('添加成员功能开发中')
}

function handleRemoveMember(member) {
  ElMessage.info(`移除成员 ${member.name} 功能开发中`)
}

onMounted(loadProjectDetail)
</script>

<style scoped>
.project-detail {
  min-height: 100%;
}

.info-card {
  margin-bottom: 16px;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.header-left {
  flex: 1;
}

.project-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 8px;
}

.project-title h2 {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.project-meta {
  display: flex;
  gap: 24px;
  margin-top: 12px;
  font-size: 13px;
  color: #909399;
}

.project-meta .el-icon {
  margin-right: 4px;
}

.header-right {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.content-card :deep(.el-tabs__content) {
  padding: 20px 0;
}

.section-card {
  margin-bottom: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 进度 */
.progress-section {
  padding: 10px 0;
}

.progress-steps {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.step-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #dcdfe6;
  transition: all 0.3s;
}

.step-item.completed .step-dot {
  background: #67c23a;
}

.step-item.active .step-dot {
  background: #409eff;
  box-shadow: 0 0 0 4px rgba(64, 158, 255, 0.2);
}

.step-label {
  font-size: 12px;
  color: #909399;
}

.step-item.completed .step-label {
  color: #67c23a;
}

.step-item.active .step-label {
  color: #409eff;
  font-weight: 500;
}

/* 成员列表 */
.member-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.member-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px;
  border-radius: 6px;
  transition: background-color 0.2s;
}

.member-item:hover {
  background: #f5f7fa;
}

.member-name {
  font-size: 14px;
  color: #303133;
}

.member-role {
  font-size: 12px;
  color: #909399;
}

/* 风险评估 */
.risk-summary {
  padding: 10px 0;
}

.risk-level {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.risk-items {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.risk-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  color: #606266;
}

/* 标签页头部 */
.tab-header {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 16px;
}
</style>
