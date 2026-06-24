<template>
  <div class="inventory-buyer">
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

    <!-- 采购员业绩表 + 雷达图 -->
    <el-row :gutter="20">
      <el-col :span="14">
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">采购员业绩评估</span></template>
          <el-table :data="buyerRows" border stripe v-loading="loading" highlight-current-row @row-click="onRowClick" max-height="500">
            <el-table-column type="index" label="#" width="50" />
            <el-table-column prop="buyer_name" label="采购员" min-width="100" />
            <el-table-column prop="stock_balance" label="库存余额" width="120" align="right">
              <template #default="{ row }">{{ formatMoney(row.stock_balance) }}</template>
            </el-table-column>
            <el-table-column prop="sku_count" label="SKU数" width="80" align="right" />
            <el-table-column prop="turnover_days" label="周转天数" width="100" align="right">
              <template #default="{ row }">{{ row.turnover_days?.toFixed(1) ?? '-' }}</template>
            </el-table-column>
            <el-table-column prop="no_sales_count" label="不动销品" width="90" align="right">
              <template #default="{ row }">
                <span :style="{ color: row.no_sales_count > 0 ? '#f56c6c' : '#303133' }">{{ row.no_sales_count ?? '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="expired_count" label="过期品数" width="90" align="right">
              <template #default="{ row }">
                <span :style="{ color: row.expired_count > 0 ? '#f56c6c' : '#303133' }">{{ row.expired_count ?? '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="周转分" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="scoreType(row.turnover_score)" size="small">{{ row.turnover_score ?? '-' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="效期分" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="scoreType(row.expiry_score)" size="small">{{ row.expiry_score ?? '-' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="备货分" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="scoreType(row.stocking_score)" size="small">{{ row.stocking_score ?? '-' }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="10">
        <el-card shadow="hover" class="section-card">
          <template #header>
            <span class="section-title">{{ selectedBuyer || '采购员' }} 能力雷达图</span>
          </template>
          <div v-if="selectedBuyer" ref="radarChartRef" class="chart-container"></div>
          <el-empty v-else description="点击左侧表格行查看雷达图" :image-size="80" />
        </el-card>

        <!-- 评分说明 -->
        <el-card shadow="hover" class="section-card">
          <template #header><span class="section-title">评分规则说明</span></template>
          <el-descriptions :column="1" border size="small">
            <el-descriptions-item label="周转分 (0-100)">周转天数越短分数越高，反映采购员对库存周转的控制能力</el-descriptions-item>
            <el-descriptions-item label="效期分 (0-100)">过期品和近效期品越少分数越高，反映采购员对商品效期的管理能力</el-descriptions-item>
            <el-descriptions-item label="备货分 (0-100)">不动销品越少、库销比越合理分数越高，反映采购员的备货合理性</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getBuyerPerformance } from '@/api/inventory'
import { getProjectList } from '@/api/project'

const filterForm = reactive({ projectId: null, period: '' })
const projectList = ref([])
const loading = ref(false)
const buyerRows = ref([])
const selectedBuyer = ref('')

const radarChartRef = ref(null)
let radarChart = null

function formatMoney(v) {
  if (v == null) return '-'
  return '¥' + Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function scoreType(score) {
  if (score == null) return 'info'
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}

function initChart() {
  if (radarChartRef.value) radarChart = echarts.init(radarChartRef.value)
}

function updateRadarChart(row) {
  if (!radarChart) return
  radarChart.setOption({
    tooltip: {},
    radar: {
      indicator: [
        { name: '周转分', max: 100 },
        { name: '效期分', max: 100 },
        { name: '备货分', max: 100 },
      ],
      shape: 'polygon',
      radius: '65%',
    },
    series: [{
      type: 'radar',
      data: [{
        value: [row.turnover_score || 0, row.expiry_score || 0, row.stocking_score || 0],
        name: row.buyer_name,
        areaStyle: { color: 'rgba(64, 158, 255, 0.2)' },
        lineStyle: { color: '#409eff', width: 2 },
        itemStyle: { color: '#409eff' },
      }],
    }],
  })
}

async function onRowClick(row) {
  selectedBuyer.value = row.buyer_name
  await nextTick()
  initChart()
  updateRadarChart(row)
}

async function loadData() {
  if (!filterForm.projectId || !filterForm.period) return
  loading.value = true
  try {
    const res = await getBuyerPerformance(filterForm.projectId, filterForm.period)
    buyerRows.value = res.data?.buyers || []
    // Reset selection
    selectedBuyer.value = ''
    if (radarChart) {
      radarChart.clear()
    }
  } catch (e) {
    ElMessage.error('加载数据失败: ' + (e.response?.data?.message || e.message))
  } finally {
    loading.value = false
  }
}

function handleResize() { radarChart?.resize() }

onMounted(async () => {
  try {
    const res = await getProjectList({ page: 1, page_size: 100 })
    projectList.value = res.data || []
  } catch { /* ignore */ }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  radarChart?.dispose()
})
</script>

<style scoped>
.filter-card { margin-bottom: 20px; }
.section-card { margin-bottom: 20px; }
.section-title { font-weight: 600; font-size: 15px; }
.chart-container { width: 100%; height: 320px; }
</style>
