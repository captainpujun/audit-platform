<template>
  <div class="misstatement-page">
    <div class="page-header">
      <h2>错报台账</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        新增错报
      </el-button>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="项目">
          <el-select v-model="filterForm.project_id" placeholder="选择项目" clearable style="width: 200px">
            <el-option label="XX集团年报审计" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="未整改" value="open" />
            <el-option label="整改中" value="in_progress" />
            <el-option label="已整改" value="resolved" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="misstatementList" stripe>
        <el-table-column prop="code" label="编号" width="120" />
        <el-table-column prop="project_name" label="所属项目" width="180" />
        <el-table-column prop="account" label="涉及科目" width="140" />
        <el-table-column prop="description" label="错报描述" min-width="250" show-overflow-tooltip />
        <el-table-column prop="amount" label="错报金额" width="140" align="right">
          <template #default="{ row }">¥{{ formatMoney(row.amount) }}</template>
        </el-table-column>
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'material' ? 'danger' : row.type === 'significant' ? 'warning' : 'info'" size="small">
              {{ typeMap[row.type] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="整改状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="AI分析" width="100">
          <template #default="{ row }">
            <AIFeatureSlot feature-type="misstatement_analysis" label="AI分析" :biz-id="row.id" biz-type="misstatement" size="small" :show-label="false" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDetail(row)">详情</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" link size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" layout="total, prev, pager, next" @current-change="fetchList" />
      </div>
    </el-card>

    <!-- 新增对话框 -->
    <el-dialog v-model="dialogVisible" title="新增错报" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="所属项目" prop="project_id">
          <el-select v-model="form.project_id" placeholder="选择项目" style="width: 100%">
            <el-option label="XX集团年报审计" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="涉及科目" prop="account">
          <el-input v-model="form.account" placeholder="如：应收账款" />
        </el-form-item>
        <el-form-item label="错报描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="描述错报事项" />
        </el-form-item>
        <el-form-item label="错报金额" prop="amount">
          <el-input v-model="form.amount" placeholder="元" />
        </el-form-item>
        <el-form-item label="错报类型" prop="type">
          <el-radio-group v-model="form.type">
            <el-radio-button label="material">重大</el-radio-button>
            <el-radio-button label="significant">重大性</el-radio-button>
            <el-radio-button label="immaterial">不重大</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="整改建议">
          <el-input v-model="form.suggestion" type="textarea" :rows="2" placeholder="整改建议" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import AIFeatureSlot from '@/components/common/AIFeatureSlot.vue'
import { getMisstatementList, createMisstatement, deleteMisstatement } from '@/api/rectification'

const statusMap = { open: '未整改', in_progress: '整改中', resolved: '已整改' }
const typeMap = { material: '重大', significant: '重大性', immaterial: '不重大' }
const statusTagType = (s) => ({ open: 'danger', in_progress: 'warning', resolved: 'success' }[s] || '')
function formatMoney(v) { return v ? Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2 }) : '0.00' }

const loading = ref(false)
const total = ref(0)
const misstatementList = ref([])
const filterForm = reactive({ project_id: '', status: '' })
const pagination = reactive({ page: 1, pageSize: 20 })
const dialogVisible = ref(false)
const formRef = ref(null)
const form = reactive({ project_id: '', account: '', description: '', amount: '', type: 'significant', suggestion: '' })
const formRules = {
  project_id: [{ required: true, message: '请选择项目', trigger: 'change' }],
  description: [{ required: true, message: '请输入错报描述', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...filterForm,
    }
    const res = await getMisstatementList(params)
    misstatementList.value = res.data?.items || res.data || []
    total.value = res.data?.total || res.total || 0
  } catch (e) {
    console.error('获取错报列表失败:', e)
    misstatementList.value = []
    total.value = 0
  } finally { loading.value = false }
}

function showCreateDialog() { Object.assign(form, { project_id: '', account: '', description: '', amount: '', type: 'significant', suggestion: '' }); dialogVisible.value = true }
function showDetail(row) { ElMessage.info(`查看错报详情: ${row.code}`) }
async function handleSubmit() {
  try {
    await createMisstatement(form)
    dialogVisible.value = false
    ElMessage.success('创建成功')
    fetchList()
  } catch (e) { ElMessage.error('创建失败: ' + (e.message || '未知错误')) }
}
async function handleDelete(id) {
  try {
    await deleteMisstatement(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) { ElMessage.error('删除失败: ' + (e.message || '未知错误')) }
}

onMounted(fetchList)
</script>

<style scoped>
.misstatement-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
</style>
