<template>
  <div class="inventory-supplier">
    <!-- 顶部筛选 -->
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
          <el-button type="primary" @click="loadData" :loading="loading" :disabled="!filterForm.projectId || !filterForm.period">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 供应商库存数据总览 -->
    <el-card shadow="hover" class="section-card">
      <template #header><span class="section-title">供应商库存数据总览</span></template>
      <el-table :data="supplierRows" border stripe v-loading="loading" max-height="400">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="supplier_name" label="供应商" min-width="150" show-overflow-tooltip />
        <el-table-column prop="stock_balance" label="库存余额" width="130" align="right">
          <template #default="{ row }">{{ formatMoney(row.stock_balance) }}</template>
        </el-table-column>
        <el-table-column prop="stock_count" label="库存数量" width="100" align="right" />
        <el-table-column prop="turnover_days" label="周转天数" width="100" align="right">
          <template #default="{ row }">{{ row.turnover_days?.toFixed(1) ?? '-' }}</template>
        </el-table-column>
        <el-table-column prop="inventory_sales_ratio" label="库销比" width="90" align="right">
          <template #default="{ row }">
            <span :style="{ color: row.inventory_sales_ratio > 3 ? '#f56c6c' : '#303133', fontWeight: row.inventory_sales_ratio > 3 ? 600 : 400 }">
              {{ row.inventory_sales_ratio?.toFixed(2) ?? '-' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="expired_amount" label="过期金额" width="120" align="right">
          <template #default="{ row }">
            <span :style="{ color: row.expired_amount > 0 ? '#f56c6c' : '#303133' }">{{ formatMoney(row.expired_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="near_expiry_amount" label="近效期金额" width="120" align="right">
          <template #default="{ row }">{{ formatMoney(row.near_expiry_amount) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="showSupplierTrend(row.supplier_name)">趋势</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 三栏TOP10 -->
    <el-row :gutter="20">
      <!-- 库存积压TOP -->
      <el-col :span="8">
        <el-card shadow="hover" class="section-card">
          <template #header>
            <span class="section-title">库存积压 TOP10</span>
            <el-tag type="danger" size="small" style="margin-left: 8px">库销比&gt;3</el-tag>
          </template>
          <el-table :data="backlogRows" size="small" v-loading="loading" max-height="350">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="supplier_name" label="供应商" min-width="100" show-overflow-tooltip />
            <el-table-column prop="stock_balance" label="库存余额" width="100" align="right">
              <template #default="{ row }">{{ formatMoney(row.stock_balance) }}</template>
            </el-table-column>
            <el-table-column prop="inventory_sales_ratio" label="库销比" width="70" align="right">
              <template #default="{ row }">
                <span style="color: #f56c6c; font-weight: 600">{{ row.inventory_sales_ratio?.toFixed(1) }}</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 异常库龄TOP -->
      <el-col :span="8">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">异常库龄 TOP10</span></template>
          <el-table :data="abnormalRows" size="small" v-loading="loading" max-height="350">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="supplier_name" label="供应商" min-width="100" show-overflow-tooltip />
            <el-table-column prop="expired_amount" label="过期金额" width="90" align="right">
              <template #default="{ row }">
                <span style="color: #f56c6c">{{ formatMoney(row.expired_amount) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="near_expiry_amount" label="近效期" width="80" align="right">
              <template #default="{ row }">{{ formatMoney(row.near_expiry_amount) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 畅销备货TOP -->
      <el-col :span="8">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">畅销备货 TOP10</span></template>
          <el-table :data="hotRows" size="small" v-loading="loading" max-height="350">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="supplier_name" label="供应商" min-width="100" show-overflow-tooltip />
            <el-table-column prop="avg_sales_3m" label="3月均销售" width="100" align="right">
              <template #default="{ row }">{{ formatMoney(row.avg_sales_3m) }}</template>
            </el-table-column>
            <el-table-column prop="stock_balance" label="库存余额" width="90" align="right">
              <template #default="{ row }">{{ formatMoney(row.stock_balance) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 单供应商趋势 -->
    <el-card shadow="hover" class="section-card" v-if="selectedSupplier">
      <template #header>
        <span class="section-title">{{ selectedSupplier }} — 库存趋势</span>
      </template>
      <div ref="trendChartRef" class="chart-container"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getSupplierOverview, getSupplierBacklog, getSupplierAbnormalAge, getSupplierHotSelling, getSupplierTrend } from '@/api/inventory'
import { getProjectList } from '@/api/project'

const filterForm = reactive({ projectId: null, period: '' })
const projectList = ref([])
const loading = ref(false)

const supplierRows = ref([])
const backlogRows = ref([])
const abnormalRows = ref([])
const hotRows = ref([])

const selectedSupplier = ref('')
const trendChartRef = ref(null)
let trendChart = null

function formatMoney(v) {
  if (v == null) return '-'
  return '¥' + Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function initChart() {
  if (trendChartRef.value) trendChart = echarts.init(trendChartRef.value)
}

function updateTrendChart(data) {
  if (!trendChart || !data || data.length === 0) return
  const periods = data.map(d => d.period)
  trendChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['库存余额', '销售额', '库销比'], bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '12%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: periods },
    yAxis: [
      { type: 'value', name: '金额', axisLabel: { formatter: v => (v / 10000).toFixed(0) + '万' } },
      { type: 'value', name: '库销比', position: 'right' },
    ],
    series: [
      {
        name: '库存余额', type: 'bar', data: data.map(d => d.stock_balance || 0),
        itemStyle: { color: '#409eff', borderRadius: [4, 4, 0, 0] }, barMaxWidth: 30,
      },
      {
        name: '销售额', type: 'bar', data: data.map(d => d.sales_amount || 0),
        itemStyle: { color: '#67c23a', borderRadius: [4, 4, 0, 0] }, barMaxWidth: 30,
      },
      {
        name: '库销比', type: 'line', yAxisIndex: 1, data: data.map(d => d.inventory_sales_ratio),
        lineStyle: { color: '#e6a23c', width: 2 }, itemStyle: { color: '#e6a23c' },
        smooth: true,
      },
    ],
  })
}

async function showSupplierTrend(supplierName) {
  if (!filterForm.projectId || !supplierName) return
  selectedSupplier.value = supplierName
  await nextTick()
  initChart()
  try {
    const res = await getSupplierTrend(filterForm.projectId, supplierName, 6)
    updateTrendChart(res.data || [])
  } catch (e) {
    ElMessage.error('加载供应商趋势失败: ' + (e.response?.data?.message || e.message))
  }
}

async function loadData() {
  if (!filterForm.projectId || !filterForm.period) return
  loading.value = true
  try {
    const [overviewRes, backlogRes, abnormalRes, hotRes] = await Promise.all([
      getSupplierOverview(filterForm.projectId, filterForm.period),
      getSupplierBacklog(filterForm.projectId, filterForm.period),
      getSupplierAbnormalAge(filterForm.projectId, filterForm.period),
      getSupplierHotSelling(filterForm.projectId, filterForm.period),
    ])
    supplierRows.value = overviewRes.data?.suppliers || []
    backlogRows.value = backlogRes.data?.backlog || []
    abnormalRows.value = abnormalRes.data?.abnormal_age || []
    hotRows.value = hotRes.data?.hot_selling || []
  } catch (e) {
    ElMessage.error('加载数据失败: ' + (e.response?.data?.message || e.message))
  } finally {
    loading.value = false
  }
}

function handleResize() { trendChart?.resize() }

onMounted(async () => {
  try {
    const res = await getProjectList({ page: 1, page_size: 100 })
    projectList.value = res.data || []
  } catch { /* ignore */ }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
})
</script>

<style scoped>
.filter-card { margin-bottom: 20px; }
.section-card { margin-bottom: 20px; }
.section-title { font-weight: 600; font-size: 15px; }
.chart-container { width: 100%; height: 350px; }
</style>
