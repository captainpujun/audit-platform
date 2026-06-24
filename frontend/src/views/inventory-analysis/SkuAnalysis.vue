<template>
  <div class="inventory-sku">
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

    <!-- 4类TOP10 -->
    <el-row :gutter="20">
      <!-- 畅销TOP -->
      <el-col :span="12">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">畅销品 TOP10</span></template>
          <el-table :data="bestSelling" size="small" v-loading="loading" max-height="300">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="product_name" label="商品" min-width="120" show-overflow-tooltip />
            <el-table-column prop="product_code" label="编码" width="100" show-overflow-tooltip />
            <el-table-column prop="sales_amount" label="销售额" width="100" align="right">
              <template #default="{ row }">{{ formatMoney(row.sales_amount) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="60">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click="showSkuTrend(row)">趋势</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 滞销TOP -->
      <el-col :span="12">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">滞销品 TOP10</span></template>
          <el-table :data="slowMoving" size="small" v-loading="loading" max-height="300">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="product_name" label="商品" min-width="120" show-overflow-tooltip />
            <el-table-column prop="product_code" label="编码" width="100" show-overflow-tooltip />
            <el-table-column prop="turnover_days" label="周转天数" width="90" align="right">
              <template #default="{ row }">
                <span style="color: #f56c6c">{{ row.turnover_days?.toFixed(0) ?? '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="stock_balance" label="库存余额" width="100" align="right">
              <template #default="{ row }">{{ formatMoney(row.stock_balance) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="60">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click="showSkuTrend(row)">趋势</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 近效期TOP -->
      <el-col :span="12">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">近效期品 TOP10</span></template>
          <el-table :data="nearExpiry" size="small" v-loading="loading" max-height="300">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="product_name" label="商品" min-width="120" show-overflow-tooltip />
            <el-table-column prop="product_code" label="编码" width="100" show-overflow-tooltip />
            <el-table-column prop="near_expiry_amount" label="近效期金额" width="110" align="right">
              <template #default="{ row }">
                <span style="color: #e6a23c">{{ formatMoney(row.near_expiry_amount) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="expired_amount" label="过期金额" width="100" align="right">
              <template #default="{ row }">
                <span :style="{ color: row.expired_amount > 0 ? '#f56c6c' : '#303133' }">{{ formatMoney(row.expired_amount) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="60">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click="showSkuTrend(row)">趋势</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 库存差异TOP -->
      <el-col :span="12">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">库存差异 TOP10</span></template>
          <el-table :data="stockDiff" size="small" v-loading="loading" max-height="300">
            <el-table-column type="index" label="#" width="40" />
            <el-table-column prop="product_name" label="商品" min-width="120" show-overflow-tooltip />
            <el-table-column prop="product_code" label="编码" width="100" show-overflow-tooltip />
            <el-table-column prop="stock_diff" label="差异量" width="90" align="right">
              <template #default="{ row }">
                <span :style="{ color: row.stock_diff > 0 ? '#f56c6c' : '#67c23a' }">{{ row.stock_diff?.toFixed(0) ?? '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="stock_balance" label="库存余额" width="100" align="right">
              <template #default="{ row }">{{ formatMoney(row.stock_balance) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="60">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click="showSkuTrend(row)">趋势</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 单SKU趋势 -->
    <el-card shadow="hover" class="section-card" v-if="selectedSku">
      <template #header>
        <span class="section-title">{{ selectedSku.name }}（{{ selectedSku.code }}）— 库存趋势</span>
      </template>
      <div ref="trendChartRef" class="chart-container"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getSkuTops, getSkuTrend } from '@/api/inventory'
import { getProjectList } from '@/api/project'

const filterForm = reactive({ projectId: null, period: '' })
const projectList = ref([])
const loading = ref(false)

const bestSelling = ref([])
const slowMoving = ref([])
const nearExpiry = ref([])
const stockDiff = ref([])

const selectedSku = ref(null)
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
    legend: { data: ['库存余额', '销售额', '周转天数'], bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '12%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: periods },
    yAxis: [
      { type: 'value', name: '金额', axisLabel: { formatter: v => (v / 10000).toFixed(0) + '万' } },
      { type: 'value', name: '天数', position: 'right' },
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
        name: '周转天数', type: 'line', yAxisIndex: 1, data: data.map(d => d.turnover_days),
        lineStyle: { color: '#e6a23c', width: 2 }, itemStyle: { color: '#e6a23c' },
        smooth: true,
      },
    ],
  })
}

async function showSkuTrend(row) {
  if (!filterForm.projectId || !row.product_id) return
  selectedSku.value = { name: row.product_name, code: row.product_code }
  await nextTick()
  // Dispose old chart to avoid stale state
  if (trendChart) { trendChart.dispose(); trendChart = null }
  initChart()
  try {
    const res = await getSkuTrend(filterForm.projectId, row.product_id, 6)
    updateTrendChart(res.data || [])
  } catch (e) {
    ElMessage.error('加载SKU趋势失败: ' + (e.response?.data?.message || e.message))
  }
}

async function loadData() {
  if (!filterForm.projectId || !filterForm.period) return
  loading.value = true
  try {
    const res = await getSkuTops(filterForm.projectId, filterForm.period, 10)
    const data = res.data || {}
    bestSelling.value = data.best_selling || []
    slowMoving.value = data.slow_moving || []
    nearExpiry.value = data.near_expiry || []
    stockDiff.value = data.stock_diff || []
    // Reset selection
    selectedSku.value = null
    if (trendChart) { trendChart.dispose(); trendChart = null }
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
