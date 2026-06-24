<template>
  <div class="inventory-dashboard">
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
          <el-button type="primary" @click="loadDashboard" :disabled="!filterForm.projectId || !filterForm.period">刷新数据</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- KPI 卡片 -->
    <el-row :gutter="20" class="kpi-row">
      <el-col :span="4" v-for="kpi in kpiCards" :key="kpi.label">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-label">{{ kpi.label }}</div>
          <div class="kpi-value" :style="{ color: kpi.color }">{{ kpi.value }}</div>
          <div class="kpi-sub" v-if="kpi.sub">{{ kpi.sub }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区第一行 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span class="chart-title">品类库存金额分布</span></template>
          <div ref="categoryChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span class="chart-title">周转类型分布</span></template>
          <div ref="turnoverChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区第二行 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span class="chart-title">近效期TOP产品 (净跌价)</span></template>
          <el-table :data="nearExpiryTop" border stripe max-height="300">
            <el-table-column type="index" label="#" width="50" />
            <el-table-column prop="product_name" label="商品名称" min-width="160" show-overflow-tooltip />
            <el-table-column prop="category" label="品类" width="90" />
            <el-table-column prop="months_to_expiry" label="距过期月数" width="100" align="right" />
            <el-table-column prop="net_depreciation" label="净跌价" width="110" align="right">
              <template #default="{ row }">
                <span style="color: #f56c6c; font-weight: 600;">{{ formatMoney(row.net_depreciation) }}</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span class="chart-title">慢周转TOP产品 (周转天数)</span></template>
          <el-table :data="slowMovingTop" border stripe max-height="300">
            <el-table-column type="index" label="#" width="50" />
            <el-table-column prop="product_name" label="商品名称" min-width="160" show-overflow-tooltip />
            <el-table-column prop="category" label="品类" width="90" />
            <el-table-column prop="turnover_days" label="周转天数" width="100" align="right">
              <template #default="{ row }">
                <span style="color: #e6a23c; font-weight: 600;">{{ row.turnover_days?.toFixed(1) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="stock_share" label="库存占比%" width="100" align="right">
              <template #default="{ row }">{{ row.stock_share?.toFixed(2) }}%</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 效期分段分析 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header><span class="chart-title">效期分段金额分析</span></template>
          <div ref="expiryChartRef" class="chart-container-wide"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getSummary, getNearExpiryTop, getSlowMovingTop } from '@/api/inventory'
import { getProjectList } from '@/api/project'

const filterForm = reactive({ projectId: null, period: '' })
const projectList = ref([])

// KPI
const kpiCards = ref([
  { label: '库存商品总数', value: '-', color: '#303133', sub: '' },
  { label: '库存总额(财)', value: '-', color: '#409eff', sub: '' },
  { label: '库存差异合计', value: '-', color: '#f56c6c', sub: '' },
  { label: '跌价准备合计', value: '-', color: '#e6a23c', sub: '' },
  { label: '平均周转天数', value: '-', color: '#67c23a', sub: '' },
  { label: '不动销品数', value: '-', color: '#909399', sub: '' },
  { label: '近效期品数', value: '-', color: '#f56c6c', sub: '' },
])

// TOP数据
const nearExpiryTop = ref([])
const slowMovingTop = ref([])

// ECharts
const categoryChartRef = ref(null)
const turnoverChartRef = ref(null)
const expiryChartRef = ref(null)
let categoryChart = null
let turnoverChart = null
let expiryChart = null

function formatMoney(v) {
  if (v == null) return '-'
  return '¥' + Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function initCharts() {
  if (categoryChartRef.value) categoryChart = echarts.init(categoryChartRef.value)
  if (turnoverChartRef.value) turnoverChart = echarts.init(turnoverChartRef.value)
  if (expiryChartRef.value) expiryChart = echarts.init(expiryChartRef.value)
}

function updateCategoryChart(data) {
  if (!categoryChart || !data) return
  const categories = data.map(d => d.category)
  const stockValues = data.map(d => d.total_closing_stock || 0)
  categoryChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '4%', bottom: '8%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: categories, axisLabel: { rotate: 30, fontSize: 11 } },
    yAxis: { type: 'value', name: '金额', axisLabel: { formatter: v => (v / 10000).toFixed(0) + '万' } },
    series: [{
      name: '期末库存',
      type: 'bar',
      data: stockValues,
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#409eff' }, { offset: 1, color: '#79bbff' }
      ]), borderRadius: [4, 4, 0, 0] },
      barMaxWidth: 40,
    }]
  })
}

function updateTurnoverChart(data) {
  if (!turnoverChart || !data) return
  const colors = { '首次采购': '#909399', '不动销': '#f56c6c', '慢周转': '#e6a23c', '正常': '#67c23a' }
  const pieData = data.map(d => ({
    name: d.turnover_type,
    value: d.product_count,
    itemStyle: { color: colors[d.turnover_type] || '#409eff' },
  }))
  turnoverChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}个 ({d}%)' },
    legend: { bottom: 0, itemWidth: 12, itemHeight: 12 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: true,
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, formatter: '{b}\n{c}个' },
      data: pieData,
    }]
  })
}

function updateExpiryChart(data) {
  if (!expiryChart || !data) return
  const segments = ['已过期', '0-6个月', '7-9个月', '9个月以上']
  const segmentData = segments.map(seg => {
    const found = data.find(d => d.expiry_segment === seg)
    return found ? (found.total_net_depreciation || 0) : 0
  })
  const barColors = ['#f56c6c', '#e6a23c', '#409eff', '#67c23a']
  expiryChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, formatter: params => {
      const p = params[0]
      return `${p.name}<br/>净跌价: ¥${Number(p.value).toLocaleString()}`
    }},
    grid: { left: '3%', right: '4%', bottom: '8%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: segments },
    yAxis: { type: 'value', name: '净跌价金额', axisLabel: { formatter: v => (v / 10000).toFixed(0) + '万' } },
    series: [{
      type: 'bar',
      data: segmentData.map((v, i) => ({ value: v, itemStyle: { color: barColors[i], borderRadius: [4, 4, 0, 0] } })),
      barMaxWidth: 60,
      label: { show: true, position: 'top', formatter: p => '¥' + Number(p.value).toLocaleString(), fontSize: 11 },
    }]
  })
}

async function loadDashboard() {
  if (!filterForm.projectId || !filterForm.period) return
  try {
    const [summaryRes, nearRes, slowRes] = await Promise.all([
      getSummary(filterForm.projectId, filterForm.period),
      getNearExpiryTop(filterForm.projectId, filterForm.period),
      getSlowMovingTop(filterForm.projectId, filterForm.period),
    ])

    const s = summaryRes.data || {}
    kpiCards.value[0].value = s.total_products ?? '-'
    kpiCards.value[1].value = formatMoney(s.total_closing_stock_financial)
    kpiCards.value[2].value = formatMoney(s.total_stock_diff)
    kpiCards.value[3].value = formatMoney(s.total_net_depreciation)
    kpiCards.value[4].value = s.avg_turnover_days != null ? s.avg_turnover_days.toFixed(1) + '天' : '-'
    kpiCards.value[5].value = s.no_sales_count ?? '-'
    kpiCards.value[6].value = s.near_expiry_count ?? '-'

    nearExpiryTop.value = nearRes.data || []
    slowMovingTop.value = slowRes.data || []

    await nextTick()
    updateCategoryChart(s.category_distribution)
    updateTurnoverChart(s.turnover_distribution)
    updateExpiryChart(s.expiry_distribution)
  } catch (e) {
    ElMessage.error('加载数据失败: ' + (e.response?.data?.message || e.message))
  }
}

function handleResize() {
  categoryChart?.resize()
  turnoverChart?.resize()
  expiryChart?.resize()
}

onMounted(async () => {
  try {
    const res = await getProjectList({ page: 1, page_size: 100 })
    projectList.value = res.data || []
  } catch { /* ignore */ }
  await nextTick()
  initCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  categoryChart?.dispose()
  turnoverChart?.dispose()
  expiryChart?.dispose()
})
</script>

<style scoped>
.inventory-dashboard {
  padding: 0;
}
.filter-card {
  margin-bottom: 20px;
}
.kpi-row {
  margin-bottom: 20px;
}
.kpi-card {
  text-align: center;
  border-radius: 8px;
  transition: transform 0.3s;
}
.kpi-card:hover {
  transform: translateY(-2px);
}
.kpi-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}
.kpi-value {
  font-size: 22px;
  font-weight: 700;
}
.kpi-sub {
  font-size: 11px;
  color: #c0c4cc;
  margin-top: 4px;
}
.chart-row {
  margin-bottom: 20px;
}
.chart-title {
  font-weight: 600;
  font-size: 15px;
}
.chart-container {
  width: 100%;
  height: 300px;
}
.chart-container-wide {
  width: 100%;
  height: 260px;
}
</style>
