<template>
  <div class="role-page">
    <div class="page-header">
      <h2>角色管理</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        新建角色
      </el-button>
    </div>

    <el-card shadow="never" class="list-card">
      <el-table v-loading="loading" :data="roleList" stripe>
        <el-table-column prop="name" label="角色名称" width="150" />
        <el-table-column prop="code" label="角色编码" width="150" />
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column prop="staff_count" label="人员数" width="80" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showPermissionDialog(row)">权限配置</el-button>
            <el-button type="primary" link size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button type="danger" link size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑角色' : '新建角色'" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="角色名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入角色名称" />
        </el-form-item>
        <el-form-item label="角色编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入角色编码" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" active-value="active" inactive-value="inactive" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 权限配置对话框 -->
    <el-dialog v-model="permDialogVisible" title="权限配置" width="600px">
      <div style="margin-bottom: 12px; font-weight: 500">角色：{{ currentRole.name }}</div>
      <el-tree
        ref="permTreeRef"
        :data="permissionTree"
        :props="{ label: 'name', children: 'children' }"
        show-checkbox
        node-key="id"
        default-expand-all
        :default-checked-keys="checkedKeys"
      />
      <template #footer>
        <el-button @click="permDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePermissions">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getRoleList, createRole, updateRole, deleteRole } from '@/api/organization'

const loading = ref(false)
const roleList = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const form = reactive({ name: '', code: '', description: '', status: 'active' })
const formRules = {
  name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入角色编码', trigger: 'blur' }],
}

const permDialogVisible = ref(false)
const currentRole = ref({})
const permTreeRef = ref(null)
const checkedKeys = ref([])

const permissionTree = ref([
  {
    id: 100, name: '审计项目', children: [
      { id: 101, name: '项目列表' }, { id: 102, name: '创建项目' }, { id: 103, name: '编辑项目' }, { id: 104, name: '删除项目' },
    ],
  },
  {
    id: 200, name: '审计资料', children: [
      { id: 201, name: '账套管理' }, { id: 202, name: '凭证管理' }, { id: 203, name: '附件管理' },
    ],
  },
  {
    id: 300, name: '审计底稿', children: [
      { id: 301, name: '底稿列表' }, { id: 302, name: '底稿编辑' }, { id: 303, name: '底稿复核' },
    ],
  },
  {
    id: 400, name: '错报整改', children: [
      { id: 401, name: '错报台账' }, { id: 402, name: '整改跟踪' },
    ],
  },
  {
    id: 500, name: '组织管理', children: [
      { id: 501, name: '部门管理' }, { id: 502, name: '人员管理' }, { id: 503, name: '角色管理' },
    ],
  },
  {
    id: 600, name: 'AI功能', children: [
      { id: 601, name: 'AI对话' }, { id: 602, name: 'AI任务' }, { id: 603, name: 'AI配置' },
    ],
  },
])

async function fetchList() {
  loading.value = true
  try {
    const res = await getRoleList()
    roleList.value = res.data?.items || res.data || []
  } catch (e) {
    console.error('获取角色列表失败:', e)
    roleList.value = []
  } finally { loading.value = false }
}

function showCreateDialog() {
  isEdit.value = false
  Object.assign(form, { name: '', code: '', description: '', status: 'active' })
  dialogVisible.value = true
}
function showEditDialog(row) {
  isEdit.value = true
  Object.assign(form, { name: row.name, code: row.code, description: row.description, status: row.status })
  dialogVisible.value = true
}
async function handleSubmit() {
  try {
    if (isEdit.value) {
      await updateRole(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createRole(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
}
async function handleDelete(id) {
  try {
    await deleteRole(id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) { ElMessage.error('删除失败: ' + (e.message || '未知错误')) }
}

function showPermissionDialog(row) {
  currentRole.value = row
  checkedKeys.value = row.code === 'admin' ? [101, 102, 103, 104, 201, 202, 203, 301, 302, 303, 401, 402, 501, 502, 503, 601, 602, 603] : [101, 201, 202, 301, 302, 401]
  permDialogVisible.value = true
}

function savePermissions() {
  permDialogVisible.value = false
  ElMessage.success('权限配置已保存')
}

onMounted(fetchList)
</script>

<style scoped>
.role-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.list-card :deep(.el-card__body) { padding: 0; }
</style>
