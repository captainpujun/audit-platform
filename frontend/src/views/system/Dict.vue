<template>
  <div class="dict-page">
    <div class="page-header">
      <h2>数据字典</h2>
      <el-button type="primary" @click="showCreateTypeDialog">
        <el-icon><Plus /></el-icon>
        新建字典
      </el-button>
    </div>

    <el-row :gutter="20">
      <!-- 左侧：字典类型列表 -->
      <el-col :span="8">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>字典类型</span>
              <el-input
                v-model="typeKeyword"
                placeholder="搜索字典"
                clearable
                size="small"
                style="width: 140px"
                @input="fetchDictTypes"
              />
            </div>
          </template>
          <div v-loading="typeLoading" class="dict-type-list">
            <div
              v-for="item in dictTypes"
              :key="item.id"
              class="dict-type-item"
              :class="{ active: item.dict_code === selectedType }"
              @click="selectType(item)"
            >
              <div class="type-info">
                <span class="type-name">{{ item.dict_name }}</span>
                <span class="type-code">{{ item.dict_code }}</span>
              </div>
              <div class="type-actions" @click.stop>
                <el-button type="primary" link size="small" @click="showEditTypeDialog(item)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteType(item)">删除</el-button>
              </div>
            </div>
            <el-empty v-if="!typeLoading && dictTypes.length === 0" description="暂无字典类型" :image-size="60" />
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：字典数据 -->
      <el-col :span="16">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>{{ selectedTypeName }} - 字典项</span>
              <el-button type="primary" link size="small" :disabled="!selectedType" @click="showAddDataDialog">添加字典项</el-button>
            </div>
          </template>
          <el-table v-loading="dataLoading" :data="dictItems" stripe size="small">
            <el-table-column prop="dict_label" label="标签" width="150" />
            <el-table-column prop="dict_value" label="值" width="120" />
            <el-table-column prop="sort_order" label="排序" width="80" />
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">{{ row.status === 1 ? '启用' : '禁用' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="remark" label="备注" show-overflow-tooltip />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="showEditDataDialog(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteData(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!dataLoading && dictItems.length === 0 && selectedType" description="暂无字典项" />
          <el-empty v-if="!selectedType" description="请先选择字典类型" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 字典类型 新建/编辑 对话框 -->
    <el-dialog v-model="typeDialogVisible" :title="typeDialogTitle" width="480px" destroy-on-close>
      <el-form ref="typeFormRef" :model="typeForm" :rules="typeRules" label-width="80px">
        <el-form-item label="字典名称" prop="dict_name">
          <el-input v-model="typeForm.dict_name" placeholder="如：审计类型" />
        </el-form-item>
        <el-form-item label="字典编码" prop="dict_code">
          <el-input v-model="typeForm.dict_code" placeholder="如：audit_type" :disabled="!!editingType" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="typeForm.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="typeForm.remark" type="textarea" :rows="2" placeholder="可选备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="typeDialogVisible = false">取消</el-button>
        <el-button type="primary" :disabled="typeSubmitting" @click="handleTypeSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 字典数据 新建/编辑 对话框 -->
    <el-dialog v-model="dataDialogVisible" :title="dataDialogTitle" width="480px" destroy-on-close>
      <el-form ref="dataFormRef" :model="dataForm" :rules="dataRules" label-width="80px">
        <el-form-item label="标签" prop="dict_label">
          <el-input v-model="dataForm.dict_label" placeholder="如：年报审计" />
        </el-form-item>
        <el-form-item label="值" prop="dict_value">
          <el-input v-model="dataForm.dict_value" placeholder="如：annual" />
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="dataForm.sort_order" :min="0" :max="9999" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="dataForm.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="dataForm.remark" type="textarea" :rows="2" placeholder="可选备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dataDialogVisible = false">取消</el-button>
        <el-button type="primary" :disabled="dataSubmitting" @click="handleDataSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getDictTypeList, createDictType, updateDictType, deleteDictType,
  getDictDataList, createDictData, updateDictData, deleteDictData,
} from '@/api/system'

// ==================== 字典类型 ====================
const typeLoading = ref(false)
const typeKeyword = ref('')
const dictTypes = ref([])
const selectedType = ref('')
const selectedTypeName = ref('')

async function fetchDictTypes() {
  typeLoading.value = true
  try {
    const res = await getDictTypeList({ keyword: typeKeyword.value || undefined })
    dictTypes.value = res.data || []
  } catch (e) {
    console.error('获取字典类型失败:', e)
  } finally {
    typeLoading.value = false
  }
}

function selectType(item) {
  selectedType.value = item.dict_code
  selectedTypeName.value = item.dict_name
  fetchDictData()
}

// 字典类型对话框
const typeDialogVisible = ref(false)
const typeDialogTitle = ref('新建字典类型')
const typeFormRef = ref(null)
const typeSubmitting = ref(false)
const editingType = ref(null)

const typeForm = reactive({
  dict_name: '',
  dict_code: '',
  status: 1,
  remark: '',
})

const typeRules = {
  dict_name: [{ required: true, message: '请输入字典名称', trigger: 'blur' }],
  dict_code: [
    { required: true, message: '请输入字典编码', trigger: 'blur' },
    { pattern: /^[a-z_]+$/, message: '仅允许小写字母和下划线', trigger: 'blur' },
  ],
}

function resetTypeForm() {
  typeForm.dict_name = ''
  typeForm.dict_code = ''
  typeForm.status = 1
  typeForm.remark = ''
  editingType.value = null
}

function showCreateTypeDialog() {
  resetTypeForm()
  typeDialogTitle.value = '新建字典类型'
  typeDialogVisible.value = true
}

function showEditTypeDialog(item) {
  editingType.value = item
  typeForm.dict_name = item.dict_name
  typeForm.dict_code = item.dict_code
  typeForm.status = item.status
  typeForm.remark = item.remark || ''
  typeDialogTitle.value = '编辑字典类型'
  typeDialogVisible.value = true
}

async function handleTypeSubmit() {
  try {
    await typeFormRef.value.validate()
  } catch {
    return
  }
  typeSubmitting.value = true
  try {
    if (editingType.value) {
      await updateDictType(editingType.value.id, {
        dict_name: typeForm.dict_name,
        status: typeForm.status,
        remark: typeForm.remark,
      })
      ElMessage.success('字典类型更新成功')
    } else {
      await createDictType({ ...typeForm })
      ElMessage.success('字典类型创建成功')
    }
    typeDialogVisible.value = false
    fetchDictTypes()
  } catch (e) {
    console.error('保存字典类型失败:', e)
  } finally {
    typeSubmitting.value = false
  }
}

async function handleDeleteType(item) {
  try {
    await ElMessageBox.confirm(
      `确定删除字典「${item.dict_name}」？将同时删除所有关联的字典项。`,
      '删除确认',
      { type: 'warning' }
    )
    await deleteDictType(item.id)
    ElMessage.success('删除成功')
    if (selectedType.value === item.dict_code) {
      selectedType.value = ''
      selectedTypeName.value = ''
      dictItems.value = []
    }
    fetchDictTypes()
  } catch (e) {
    if (e !== 'cancel') console.error('删除失败:', e)
  }
}

// ==================== 字典数据 ====================
const dataLoading = ref(false)
const dictItems = ref([])

async function fetchDictData() {
  if (!selectedType.value) return
  dataLoading.value = true
  try {
    const res = await getDictDataList(selectedType.value)
    dictItems.value = res.data || []
  } catch (e) {
    console.error('获取字典数据失败:', e)
  } finally {
    dataLoading.value = false
  }
}

// 字典数据对话框
const dataDialogVisible = ref(false)
const dataDialogTitle = ref('添加字典项')
const dataFormRef = ref(null)
const dataSubmitting = ref(false)
const editingData = ref(null)

const dataForm = reactive({
  dict_label: '',
  dict_value: '',
  sort_order: 0,
  status: 1,
  remark: '',
})

const dataRules = {
  dict_label: [{ required: true, message: '请输入标签', trigger: 'blur' }],
  dict_value: [{ required: true, message: '请输入值', trigger: 'blur' }],
}

function resetDataForm() {
  dataForm.dict_label = ''
  dataForm.dict_value = ''
  dataForm.sort_order = 0
  dataForm.status = 1
  dataForm.remark = ''
  editingData.value = null
}

function showAddDataDialog() {
  resetDataForm()
  dataDialogTitle.value = '添加字典项'
  dataDialogVisible.value = true
}

function showEditDataDialog(item) {
  editingData.value = item
  dataForm.dict_label = item.dict_label
  dataForm.dict_value = item.dict_value
  dataForm.sort_order = item.sort_order
  dataForm.status = item.status
  dataForm.remark = item.remark || ''
  dataDialogTitle.value = '编辑字典项'
  dataDialogVisible.value = true
}

async function handleDataSubmit() {
  try {
    await dataFormRef.value.validate()
  } catch {
    return
  }
  dataSubmitting.value = true
  try {
    if (editingData.value) {
      await updateDictData(editingData.value.id, {
        dict_label: dataForm.dict_label,
        dict_value: dataForm.dict_value,
        sort_order: dataForm.sort_order,
        status: dataForm.status,
        remark: dataForm.remark,
      })
      ElMessage.success('字典项更新成功')
    } else {
      await createDictData({
        dict_code: selectedType.value,
        dict_label: dataForm.dict_label,
        dict_value: dataForm.dict_value,
        sort_order: dataForm.sort_order,
        status: dataForm.status,
        remark: dataForm.remark,
      })
      ElMessage.success('字典项创建成功')
    }
    dataDialogVisible.value = false
    fetchDictData()
  } catch (e) {
    console.error('保存字典项失败:', e)
  } finally {
    dataSubmitting.value = false
  }
}

async function handleDeleteData(item) {
  try {
    await ElMessageBox.confirm(
      `确定删除字典项「${item.dict_label}」？`,
      '删除确认',
      { type: 'warning' }
    )
    await deleteDictData(item.id)
    ElMessage.success('删除成功')
    fetchDictData()
  } catch (e) {
    if (e !== 'cancel') console.error('删除失败:', e)
  }
}

// ==================== 初始化 ====================
onMounted(() => {
  fetchDictTypes()
})
</script>

<style scoped>
.dict-page { min-height: 100%; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.dict-type-list { display: flex; flex-direction: column; gap: 4px; }
.dict-type-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}
.dict-type-item:hover { background: #f5f7fa; }
.dict-type-item.active { background: #ecf5ff; color: #409eff; }
.type-info { display: flex; flex-direction: column; gap: 2px; }
.type-name { font-size: 14px; }
.type-code { font-size: 12px; color: #909399; }
.type-actions { opacity: 0; transition: opacity 0.2s; }
.dict-type-item:hover .type-actions { opacity: 1; }
</style>
