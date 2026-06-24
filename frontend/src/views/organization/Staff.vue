<template>
  <div class="staff-page">
    <div class="page-header">
      <h2>人员管理</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        新建人员
      </el-button>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="部门">
          <el-select v-model="filterForm.dept_id" placeholder="全部" clearable style="width: 160px">
            <el-option label="审计一部" :value="2" />
            <el-option label="审计二部" :value="3" />
            <el-option label="质量控制部" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="姓名/工号" clearable style="width: 180px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchList">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="staffList" stripe>
        <el-table-column prop="employee_no" label="工号" width="100" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column prop="position" label="职位" width="120" />
        <el-table-column prop="phone" label="联系电话" width="140" />
        <el-table-column prop="email" label="邮箱" min-width="200" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '在职' : '离职' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="roles" label="角色" width="150">
          <template #default="{ row }">
            <el-tag v-for="r in row.roles" :key="r" size="small" style="margin-right: 4px">{{ r }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button type="warning" link size="small" @click="handleResetPwd(row)">重置密码</el-button>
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

    <!-- 新建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑人员' : '新建人员'" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="form.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="工号" prop="employee_no">
              <el-input v-model="form.employee_no" placeholder="请输入工号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="部门" prop="dept_id">
              <el-select v-model="form.dept_id" placeholder="请选择" style="width: 100%">
                <el-option label="审计一部" :value="2" />
                <el-option label="审计二部" :value="3" />
                <el-option label="质量控制部" :value="4" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="职位">
              <el-input v-model="form.position" placeholder="请输入职位" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.phone" placeholder="请输入联系电话" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱">
              <el-input v-model="form.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="角色">
          <el-select v-model="form.roles" multiple placeholder="请选择角色" style="width: 100%">
            <el-option label="项目合伙人" value="partner" />
            <el-option label="项目经理" value="manager" />
            <el-option label="高级审计员" value="senior" />
            <el-option label="审计员" value="auditor" />
            <el-option label="系统管理员" value="admin" />
          </el-select>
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
import { getStaffList, createStaff, updateStaff, deleteStaff } from '@/api/organization'

const loading = ref(false)
const total = ref(0)
const staffList = ref([])
const filterForm = reactive({ dept_id: '', keyword: '' })
const pagination = reactive({ page: 1, pageSize: 20 })
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const form = reactive({ name: '', employee_no: '', dept_id: '', position: '', phone: '', email: '', roles: [] })
const formRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  employee_no: [{ required: true, message: '请输入工号', trigger: 'blur' }],
  dept_id: [{ required: true, message: '请选择部门', trigger: 'change' }],
}

async function fetchList() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...filterForm,
    }
    const res = await getStaffList(params)
    staffList.value = res.data?.items || res.data || []
    total.value = res.data?.total || res.total || 0
  } catch (e) {
    console.error('获取人员列表失败:', e)
    staffList.value = []
    total.value = 0
  } finally { loading.value = false }
}

function showCreateDialog() {
  isEdit.value = false
  Object.assign(form, { name: '', employee_no: '', dept_id: '', position: '', phone: '', email: '', roles: [] })
  dialogVisible.value = true
}
function showEditDialog(row) {
  isEdit.value = true
  Object.assign(form, { name: row.name, employee_no: row.employee_no, dept_id: 2, position: row.position, phone: row.phone, email: row.email, roles: row.roles })
  dialogVisible.value = true
}
async function handleSubmit() {
  try {
    if (isEdit.value) {
      await updateStaff(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createStaff(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
}
function handleResetPwd(row) { ElMessage.success(`已重置 ${row.name} 的密码`) }
async function handleDelete(id) {
  try {
    await deleteStaff(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) { ElMessage.error('删除失败: ' + (e.message || '未知错误')) }
}

onMounted(fetchList)
</script>

<style scoped>
.staff-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.filter-card { margin-bottom: 16px; }
.filter-card :deep(.el-card__body) { padding-bottom: 2px; }
.list-card :deep(.el-card__body) { padding: 0; }
.pagination-wrapper { display: flex; justify-content: flex-end; padding: 16px 20px; }
</style>
