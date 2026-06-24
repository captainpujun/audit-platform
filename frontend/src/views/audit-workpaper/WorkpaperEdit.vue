<template>
  <div class="workpaper-edit">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <el-button text @click="router.push('/audit-workpaper/list')">
          <el-icon><ArrowLeft /></el-icon>
          返回列表
        </el-button>
        <el-divider direction="vertical" />
        <span class="workpaper-name">{{ workpaper.name }}</span>
        <el-tag :type="statusTagType(workpaper.status)" size="small">{{ statusMap[workpaper.status] }}</el-tag>
      </div>
      <div class="toolbar-right">
        <AIFeatureSlot feature-type="workpaper_generate" label="AI自动生成" :biz-id="workpaperId" biz-type="workpaper" />
        <AIFeatureSlot feature-type="workpaper_review" label="AI复核" :biz-id="workpaperId" biz-type="workpaper" />
        <el-button @click="handleSave" :loading="saving">
          <el-icon><Check /></el-icon>
          保存
        </el-button>
        <el-button type="primary" @click="handleSubmit" v-if="workpaper.status === 'draft'">
          <el-icon><Upload /></el-icon>
          提交复核
        </el-button>
      </div>
    </div>

    <!-- 编辑区 -->
    <el-row :gutter="16" class="editor-area">
      <!-- 左侧：底稿内容 -->
      <el-col :span="16">
        <el-card shadow="never" class="editor-card">
          <template #header>
            <div class="card-header">
              <span>底稿内容</span>
              <div class="editor-tools">
                <el-button-group size="small">
                  <el-button @click="insertTable"><el-icon><Grid /></el-icon></el-button>
                  <el-button @click="insertChart"><el-icon><DataAnalysis /></el-icon></el-button>
                </el-button-group>
              </div>
            </div>
          </template>
          <el-input
            v-model="workpaper.content"
            type="textarea"
            :rows="20"
            placeholder="请输入底稿内容..."
            resize="vertical"
          />
        </el-card>

        <!-- 审计程序 -->
        <el-card shadow="never" class="section-card">
          <template #header>审计程序</template>
          <el-table :data="workpaper.procedures" stripe size="small">
            <el-table-column type="index" label="序号" width="60" />
            <el-table-column prop="step" label="审计步骤" min-width="200" />
            <el-table-column prop="method" label="审计方法" width="120" />
            <el-table-column prop="sample_size" label="样本量" width="80" />
            <el-table-column prop="result" label="审计结论" width="120">
              <template #default="{ row }">
                <el-tag :type="row.result === '无异常' ? 'success' : 'danger'" size="small">{{ row.result }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ $index }">
                <el-button type="danger" link size="small" @click="workpaper.procedures.splice($index, 1)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-button type="primary" link size="small" style="margin-top: 12px" @click="addProcedure">
            <el-icon><Plus /></el-icon>
            添加审计程序
          </el-button>
        </el-card>

        <!-- 审计结论 -->
        <el-card shadow="never" class="section-card">
          <template #header>审计结论</template>
          <el-input v-model="workpaper.conclusion" type="textarea" :rows="4" placeholder="请输入审计结论..." />
        </el-card>
      </el-col>

      <!-- 右侧：属性和附件 -->
      <el-col :span="8">
        <!-- 基本信息 -->
        <el-card shadow="never" class="section-card">
          <template #header>基本信息</template>
          <el-form label-width="80px" size="small">
            <el-form-item label="所属项目">{{ workpaper.project_name }}</el-form-item>
            <el-form-item label="底稿类型">{{ workpaper.type }}</el-form-item>
            <el-form-item label="编制人">{{ workpaper.author }}</el-form-item>
            <el-form-item label="复核人">{{ workpaper.reviewer || '未指定' }}</el-form-item>
            <el-form-item label="创建时间">{{ workpaper.created_at }}</el-form-item>
            <el-form-item label="更新时间">{{ workpaper.updated_at }}</el-form-item>
          </el-form>
        </el-card>

        <!-- 关联资料 -->
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-header">
              <span>关联资料</span>
              <el-button type="primary" link size="small">添加</el-button>
            </div>
          </template>
          <div class="related-files">
            <div v-for="file in workpaper.related_files" :key="file.id" class="file-item">
              <el-icon><Document /></el-icon>
              <span>{{ file.name }}</span>
            </div>
            <el-empty v-if="!workpaper.related_files?.length" description="暂无关联资料" :image-size="60" />
          </div>
        </el-card>

        <!-- 版本历史 -->
        <el-card shadow="never" class="section-card">
          <template #header>版本历史</template>
          <el-timeline>
            <el-timeline-item v-for="v in versions" :key="v.id" :timestamp="v.time" placement="top">
              <p>{{ v.action }}</p>
              <p class="version-author">{{ v.author }}</p>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'
import { getWorkpaperDetail, updateWorkpaper, submitReview } from '@/api/workpaper'

const router = useRouter()
const route = useRoute()
const workpaperId = route.params.id

const statusMap = { draft: '草稿', pending: '待复核', approved: '已通过', rejected: '已退回' }
const statusTagType = (s) => ({ draft: 'info', pending: 'warning', approved: 'success', rejected: 'danger' }[s] || '')

const loading = ref(false)
const saving = ref(false)

const workpaper = reactive({
  id: workpaperId,
  name: '',
  project_name: '',
  type: '',
  status: 'draft',
  author: '',
  reviewer: '',
  created_at: '',
  updated_at: '',
  content: '',
  conclusion: '',
  procedures: [],
  related_files: [],
})

const versions = ref([])

async function loadWorkpaper() {
  loading.value = true
  try {
    const res = await getWorkpaperDetail(workpaperId)
    const data = res.data || res
    Object.assign(workpaper, {
      id: data.id || workpaperId,
      name: data.name || '',
      project_name: data.project_name || '',
      type: data.type || '',
      status: data.status || 'draft',
      author: data.author || data.author_name || '',
      reviewer: data.reviewer || data.reviewer_name || '',
      created_at: data.created_at || '',
      updated_at: data.updated_at || '',
      content: data.content || '',
      conclusion: data.conclusion || '',
      procedures: data.procedures || [],
      related_files: data.related_files || data.attachments || [],
    })
    versions.value = data.versions || data.version_history || []
  } catch (e) {
    console.error('获取底稿详情失败:', e)
    ElMessage.error('加载底稿失败')
  } finally { loading.value = false }
}

function addProcedure() {
  workpaper.procedures.push({ step: '', method: '', sample_size: '', result: '无异常' })
}

function insertTable() { ElMessage.info('插入表格功能开发中') }
function insertChart() { ElMessage.info('插入图表功能开发中') }

async function handleSave() {
  saving.value = true
  try {
    await updateWorkpaper(workpaperId, workpaper)
    ElMessage.success('保存成功')
  } catch (e) { ElMessage.error('保存失败: ' + (e.message || '未知错误')) }
  finally { saving.value = false }
}

async function handleSubmit() {
  try {
    await submitReview(workpaperId)
    ElMessage.success('已提交复核')
    workpaper.status = 'pending'
  } catch (e) { ElMessage.error('提交失败: ' + (e.message || '未知错误')) }
}

onMounted(loadWorkpaper)
</script>

<style scoped>
.workpaper-edit { min-height: 100%; }

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 12px 20px;
  border-radius: 8px;
  margin-bottom: 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.workpaper-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.editor-area {
  margin-bottom: 20px;
}

.editor-card {
  margin-bottom: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-card {
  margin-bottom: 16px;
}

.related-files {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.file-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  border-radius: 4px;
  font-size: 13px;
  cursor: pointer;
}

.file-item:hover {
  background: #f5f7fa;
}

.version-author {
  font-size: 12px;
  color: #909399;
}
</style>
