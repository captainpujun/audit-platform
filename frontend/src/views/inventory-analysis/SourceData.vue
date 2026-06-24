<template>
  <div class="source-data">
    <!-- 顶部筛选栏 -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="审计项目">
          <el-select v-model="filterForm.projectId" placeholder="选择项目" clearable style="width: 220px">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="分析期间">
          <el-date-picker v-model="filterForm.period" type="month" placeholder="选择月份" value-format="YYYY-MM" style="width: 160px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :disabled="!filterForm.projectId">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 数据上传区 -->
    <el-row :gutter="20" class="upload-section">
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Document /></el-icon>
              <span>商品基础信息</span>
            </div>
          </template>
          <div class="upload-area">
            <el-upload
              :auto-upload="false"
              :limit="1"
              accept=".xlsx,.xls"
              :on-change="(file) => handleFileChange('products', file)"
              :file-list="uploadFiles.products"
              drag
            >
              <el-icon class="el-icon--upload"><Upload /></el-icon>
              <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
              <template #tip>
                <div class="el-upload__tip">支持 .xlsx / .xls，含商品编码、名称、品类等</div>
              </template>
            </el-upload>
            <el-button type="primary" @click="handleUpload('products')" :loading="uploading.products" :disabled="!uploadFiles.products.length" style="margin-top: 10px; width: 100%">
              上传商品信息
            </el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><DataLine /></el-icon>
              <span>进销存数据</span>
            </div>
          </template>
          <div class="upload-area">
            <el-upload
              :auto-upload="false"
              :limit="1"
              accept=".xlsx,.xls"
              :on-change="(file) => handleFileChange('ledger', file)"
              :file-list="uploadFiles.ledger"
              drag
            >
              <el-icon class="el-icon--upload"><Upload /></el-icon>
              <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
              <template #tip>
                <div class="el-upload__tip">含期初/期末库存、采购额、销售额、销售成本</div>
              </template>
            </el-upload>
            <el-button type="primary" @click="handleUpload('ledger')" :loading="uploading.ledger" :disabled="!uploadFiles.ledger.length || !filterForm.period" style="margin-top: 10px; width: 100%">
              上传进销存数据
            </el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Timer /></el-icon>
              <span>效期数据</span>
            </div>
          </template>
          <div class="upload-area">
            <el-upload
              :auto-upload="false"
              :limit="1"
              accept=".xlsx,.xls"
              :on-change="(file) => handleFileChange('expiry', file)"
              :file-list="uploadFiles.expiry"
              drag
            >
              <el-icon class="el-icon--upload"><Upload /></el-icon>
              <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
              <template #tip>
                <div class="el-upload__tip">含批次号、失效日期、数量、供应商退换货标记</div>
              </template>
            </el-upload>
            <el-button type="primary" @click="handleUpload('expiry')" :loading="uploading.expiry" :disabled="!uploadFiles.expiry.length || !filterForm.period" style="margin-top: 10px; width: 100%">
              上传效期数据
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 上传结果 -->
    <el-card v-if="uploadResult" shadow="never" class="result-card">
      <el-alert :title="uploadResult.title" :type="uploadResult.type" :closable="false" show-icon>
        <template #default>
          <div>总行数: {{ uploadResult.totalRows }}，成功: {{ uploadResult.successRows }}，失败: {{ uploadResult.errorRows }}</div>
          <div v-if="uploadResult.errors && uploadResult.errors.length" class="error-list">
            <div v-for="(err, i) in uploadResult.errors" :key="i" class="error-item">{{ err }}</div>
          </div>
        </template>
      </el-alert>
    </el-card>

    <!-- 操作按钮 -->
    <el-card shadow="never" class="action-card">
      <el-button type="success" @click="handleCalculate" :loading="calculating" :disabled="!filterForm.projectId || !filterForm.period">
        <el-icon><DataAnalysis /></el-icon>
        执行库存分析计算
      </el-button>
      <el-button @click="handleExport" :disabled="!filterForm.projectId || !filterForm.period">
        <el-icon><Download /></el-icon>
        导出分析结果
      </el-button>
    </el-card>

    <!-- 数据预览 -->
    <el-card shadow="never" class="preview-card">
      <template #header>
        <el-tabs v-model="activeTab" @tab-change="loadPreviewData">
          <el-tab-pane label="商品信息" name="products" />
          <el-tab-pane label="进销存台账" name="ledger" />
          <el-tab-pane label="效期明细" name="expiry" />
        </el-tabs>
      </template>

      <el-table :data="previewData" v-loading="previewLoading" border stripe max-height="460" style="width: 100%">
        <!-- 商品信息表 -->
        <template v-if="activeTab === 'products'">
          <el-table-column prop="product_code" label="商品编码" width="120" />
          <el-table-column prop="product_name" label="商品名称" min-width="180" show-overflow-tooltip />
          <el-table-column prop="category" label="品类" width="100" />
          <el-table-column prop="brand" label="品牌" width="100" />
          <el-table-column prop="specification" label="规格型号" width="120" />
          <el-table-column prop="unit" label="单位" width="60" />
        </template>
        <!-- 进销存表 -->
        <template v-if="activeTab === 'ledger'">
          <el-table-column prop="product_code" label="商品编码" width="120" />
          <el-table-column prop="period" label="期间" width="90" />
          <el-table-column prop="opening_stock_financial" label="期初_财务" width="100" align="right" />
          <el-table-column prop="opening_stock_business" label="期初_业务" width="100" align="right" />
          <el-table-column prop="closing_stock_financial" label="期末_财务" width="100" align="right" />
          <el-table-column prop="closing_stock_business" label="期末_业务" width="100" align="right" />
          <el-table-column prop="purchases_current" label="采购额_当月" width="110" align="right" />
          <el-table-column prop="sales_cost_current" label="销售成本_当月" width="120" align="right" />
        </template>
        <!-- 效期表 -->
        <template v-if="activeTab === 'expiry'">
          <el-table-column prop="product_code" label="商品编码" width="120" />
          <el-table-column prop="batch_no" label="批次号" width="120" />
          <el-table-column prop="expiry_date" label="失效日期" width="110" />
          <el-table-column prop="quantity" label="数量" width="80" align="right" />
          <el-table-column prop="amount" label="金额" width="100" align="right" />
          <el-table-column prop="supplier_name" label="供应商" width="150" show-overflow-tooltip />
          <el-table-column prop="supplier_returnable" label="可退换货" width="90" align="center">
            <template #default="{ row }">
              <el-tag :type="row.supplier_returnable ? 'success' : 'info'" size="small">
                {{ row.supplier_returnable ? '是' : '否' }}
              </el-tag>
            </template>
          </el-table-column>
        </template>
      </el-table>

      <el-pagination
        v-if="previewTotal > 0"
        class="pagination"
        :current-page="previewPage"
        :page-size="previewPageSize"
        :total="previewTotal"
        layout="total, prev, pager, next"
        @current-change="handlePageChange"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getProducts, getLedger, getExpiry, uploadProducts, uploadLedger, uploadExpiry, calculateAnalysis, exportAnalysis } from '@/api/inventory'
import { getProjectList } from '@/api/project'

// 筛选
const filterForm = reactive({ projectId: null, period: '' })
const projectList = ref([])

// 上传
const uploadFiles = reactive({ products: [], ledger: [], expiry: [] })
const uploading = reactive({ products: false, ledger: false, expiry: false })
const uploadResult = ref(null)
const calculating = ref(false)

// 预览
const activeTab = ref('products')
const previewData = ref([])
const previewLoading = ref(false)
const previewPage = ref(1)
const previewPageSize = ref(20)
const previewTotal = ref(0)

onMounted(async () => {
  try {
    const res = await getProjectList({ page: 1, page_size: 100 })
    projectList.value = res.data || []
  } catch { /* ignore */ }
})

function handleFileChange(type, file) {
  uploadFiles[type] = [file.raw ? { name: file.name, raw: file.raw } : file]
}

async function handleUpload(type) {
  if (!filterForm.projectId) return ElMessage.warning('请先选择审计项目')
  const file = uploadFiles[type][0]
  if (!file) return ElMessage.warning('请选择文件')

  uploading[type] = true
  uploadResult.value = null
  try {
    let res
    if (type === 'products') {
      res = await uploadProducts(filterForm.projectId, file.raw || file)
    } else {
      if (!filterForm.period) return ElMessage.warning('请先选择分析期间')
      if (type === 'ledger') res = await uploadLedger(filterForm.projectId, filterForm.period, file.raw || file)
      else res = await uploadExpiry(filterForm.projectId, filterForm.period, file.raw || file)
    }
    const d = res.data
    uploadResult.value = {
      title: `${type === 'products' ? '商品信息' : type === 'ledger' ? '进销存数据' : '效期数据'}上传完成`,
      type: d.error_rows > 0 ? 'warning' : 'success',
      totalRows: d.total_rows,
      successRows: d.success_rows,
      errorRows: d.error_rows,
      errors: d.errors,
    }
    uploadFiles[type] = []
    loadPreviewData()
  } catch (e) {
    ElMessage.error('上传失败: ' + (e.response?.data?.message || e.message))
  } finally {
    uploading[type] = false
  }
}

async function handleCalculate() {
  if (!filterForm.projectId || !filterForm.period) return ElMessage.warning('请选择项目和期间')
  try {
    await ElMessageBox.confirm('确认执行库存分析计算？将覆盖已有计算结果。', '确认', { type: 'warning' })
  } catch { return }

  calculating.value = true
  try {
    const res = await calculateAnalysis(filterForm.projectId, filterForm.period)
    ElMessage.success(`计算完成，共分析 ${res.data?.total_products || 0} 个商品`)
  } catch (e) {
    ElMessage.error('计算失败: ' + (e.response?.data?.message || e.message))
  } finally {
    calculating.value = false
  }
}

async function handleExport() {
  try {
    const res = await exportAnalysis(filterForm.projectId, filterForm.period)
    const blob = new Blob([res], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `inventory_analysis_${filterForm.period}.xlsx`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

function handleSearch() {
  previewPage.value = 1
  loadPreviewData()
}

function handlePageChange(page) {
  previewPage.value = page
  loadPreviewData()
}

async function loadPreviewData() {
  if (!filterForm.projectId) return
  previewLoading.value = true
  try {
    const params = {
      project_id: filterForm.projectId,
      page: previewPage.value,
      page_size: previewPageSize.value,
    }
    let res
    if (activeTab.value === 'products') {
      res = await getProducts(params)
    } else if (activeTab.value === 'ledger') {
      params.period = filterForm.period
      res = await getLedger(params)
    } else {
      params.period = filterForm.period
      res = await getExpiry(params)
    }
    previewData.value = res.data || []
    previewTotal.value = res.total || 0
  } catch {
    previewData.value = []
    previewTotal.value = 0
  } finally {
    previewLoading.value = false
  }
}
</script>

<style scoped>
.source-data {
  padding: 0;
}
.filter-card {
  margin-bottom: 20px;
}
.upload-section {
  margin-bottom: 20px;
}
.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}
.upload-area {
  text-align: center;
}
.result-card {
  margin-bottom: 20px;
}
.error-list {
  margin-top: 8px;
  max-height: 120px;
  overflow-y: auto;
}
.error-item {
  font-size: 12px;
  color: #f56c6c;
  margin-bottom: 2px;
}
.action-card {
  margin-bottom: 20px;
}
.preview-card {
  margin-bottom: 20px;
}
.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
