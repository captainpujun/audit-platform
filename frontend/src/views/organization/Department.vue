<template>
  <div class="department-page">
    <div class="page-header">
      <h2>部门管理</h2>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        新建部门
      </el-button>
    </div>

    <el-row :gutter="20">
      <!-- 部门树 -->
      <el-col :span="8">
        <el-card shadow="never">
          <template #header>部门结构</template>
          <el-tree
            :data="deptTree"
            :props="{ label: 'name', children: 'children' }"
            highlight-current
            default-expand-all
            @node-click="handleNodeClick"
          />
        </el-card>
      </el-col>

      <!-- 部门详情 -->
      <el-col :span="16">
        <el-card shadow="never" v-if="selectedDept">
          <template #header>
            <div class="card-header">
              <span>{{ selectedDept.name }}</span>
              <div>
                <el-button type="primary" link size="small" @click="showEditDialog(selectedDept)">编辑</el-button>
                <el-popconfirm title="确定删除该部门？" @confirm="handleDelete(selectedDept.id)">
                  <template #reference>
                    <el-button type="danger" link size="small">删除</el-button>
                  </template>
                </el-popconfirm>
              </div>
            </div>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="部门名称">{{ selectedDept.name }}</el-descriptions-item>
            <el-descriptions-item label="部门编码">{{ selectedDept.code }}</el-descriptions-item>
            <el-descriptions-item label="负责人">{{ selectedDept.leader }}</el-descriptions-item>
            <el-descriptions-item label="人员数量">{{ selectedDept.staff_count }}人</el-descriptions-item>
            <el-descriptions-item label="创建时间" :span="2">{{ selectedDept.created_at }}</el-descriptions-item>
            <el-descriptions-item label="备注" :span="2">{{ selectedDept.remark || '暂无' }}</el-descriptions-item>
          </el-descriptions>

          <!-- 部门人员 -->
          <h4 style="margin: 20px 0 12px">部门人员</h4>
          <el-table :data="selectedDept.staff" stripe size="small">
            <el-table-column prop="name" label="姓名" width="100" />
            <el-table-column prop="position" label="职位" width="120" />
            <el-table-column prop="phone" label="联系电话" width="140" />
            <el-table-column prop="email" label="邮箱" />
          </el-table>
        </el-card>
        <el-card shadow="never" v-else>
          <el-empty description="请选择左侧部门查看详情" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 新建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑部门' : '新建部门'" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="上级部门">
          <el-tree-select v-model="form.parent_id" :data="deptTree" :props="{ label: 'name', children: 'children', value: 'id' }" placeholder="无（顶级部门）" clearable style="width: 100%" />
        </el-form-item>
        <el-form-item label="部门名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入部门名称" />
        </el-form-item>
        <el-form-item label="部门编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入部门编码" />
        </el-form-item>
        <el-form-item label="负责人">
          <el-input v-model="form.leader" placeholder="请输入负责人" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" />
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
import { getDepartmentTree, createDepartment, updateDepartment, deleteDepartment } from '@/api/organization'

const loading = ref(false)
const deptTree = ref([])

async function fetchTree() {
  loading.value = true
  try {
    const res = await getDepartmentTree()
    deptTree.value = res.data || []
  } catch (e) {
    console.error('获取部门树失败:', e)
    deptTree.value = []
  } finally { loading.value = false }
}

onMounted(fetchTree)

const selectedDept = ref(null)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const form = reactive({ parent_id: null, name: '', code: '', leader: '', remark: '' })
const formRules = {
  name: [{ required: true, message: '请输入部门名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入部门编码', trigger: 'blur' }],
}

function handleNodeClick(data) { selectedDept.value = data }
function showCreateDialog() {
  isEdit.value = false
  Object.assign(form, { parent_id: selectedDept.value?.id || null, name: '', code: '', leader: '', remark: '' })
  dialogVisible.value = true
}
function showEditDialog(dept) {
  isEdit.value = true
  Object.assign(form, { parent_id: dept.parent_id, name: dept.name, code: dept.code, leader: dept.leader, remark: dept.remark })
  dialogVisible.value = true
}
async function handleSubmit() {
  try {
    if (isEdit.value) {
      await updateDepartment(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createDepartment(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchTree()
  } catch (e) { ElMessage.error('操作失败: ' + (e.message || '未知错误')) }
}
async function handleDelete(id) {
  try {
    await deleteDepartment(id)
    ElMessage.success('删除成功')
    selectedDept.value = null
    fetchTree()
  } catch (e) { ElMessage.error('删除失败: ' + (e.message || '未知错误')) }
}
</script>

<style scoped>
.department-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
