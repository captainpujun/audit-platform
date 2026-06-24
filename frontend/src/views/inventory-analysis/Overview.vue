<template>
  <div class="inventory-overview">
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
          <el-button type="success" @click="runCalculate" :loading="calculating" :disabled="!filterForm.projectId || !filterForm.period">运行V2计算</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- KPI卡片 -->
    <el-row :gutter="20" class="kpi-row">
      <el-col :span="3" v-for="(kpi, idx) in kpiCards" :key="idx">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-label">{{ kpi.label }}</div>
          <div class="kpi-value" :style="{ color: kpi.color }">{{ kpi.value }}</div>
          <div class="kpi-yoy" v-if="kpi.yoy !== null && kpi.yoy !== undefined">
            <span :style="{ color: kpi.yoy >= 0 ? '#f56c6c' : '#67c23a' }">
              {{ kpi.yoy >= 0 ? '↑' : '↓' }}{{ Math.abs(kpi.yoy).toFixed(1) }}% 同比
            </span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 分析结论 -->
    <el-card shadow="hover" class="insight-card" v-if="insights.length > 0">
      <template #header><span class="section-title">分析结论</span></template>
      <div v-for="(item, idx) in insights" :key="idx" class="insight-item">
        <el-tag :type="item.type === 'risk' ? 'danger' : item.type === 'warning' ? 'warning' : 'info'" size="small" style="margin-right: 8px">
          {{ item.type === 'risk' ? '风险' : item.type === 'warning' ? '预警' : '提示' }}
        </el-tag>
        <strong>{{ item.title }}</strong>：{{ item.description }}
        <span v-if="item.action" class="insight-action">→ {{ item.action }}</span>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getCompanyKPI, getCompanyInsights, calculateV2 } from '@/api/inventory'
import { getProjectList } from '@/api/project'

const filterForm = reactive({ projectId: null, period: '' })
const projectList = ref([])
const loading = ref(false)
const calculating = ref(false)

const kpiCards = ref([
  { label: '商品总数', value: '-', color: '#303133', yoy: null },
  { label: '期末库存', value: '-', color: '#409eff', yoy: null },
  { label: '当月销售', value: '-', color: '#67c23a', yoy: null },
  { label: '当月采购', value: '-', color: '#e6a23c', yoy: null },
  { label: '平均周转天数', value: '-', color: '#909399', yoy: null },
  { label: '库销比', value: '-', color: '#409eff', yoy: null },
  { label: '不动销品数', value: '-', color: '#f56c6c', yoy: null },
  { label: '近效期品数', value: '-', color: '#f56c6c', yoy: null },
])

const insights = ref([])

function formatMoney(v) {
  if (v == null) return '-'
  return '¥' + Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

async function loadData() {
  if (!filterForm.projectId || !filterForm.period) return
  loading.value = true
  try {
    const [kpiRes, insightRes] = await Promise.all([
      getCompanyKPI(filterForm.projectId, filterForm.period),
      getCompanyInsights(filterForm.projectId, filterForm.period),
    ])

    const kpi = kpiRes.data || {}
    kpiCards.value[0].value = kpi.total_products ?? '-'
    kpiCards.value[0].yoy = null
    kpiCards.value[1].value = formatMoney(kpi.total_closing_stock)
    kpiCards.value[1].yoy = kpi.yoy_stock_change
    kpiCards.value[2].value = formatMoney(kpi.total_sales)
    kpiCards.value[2].yoy = kpi.yoy_sales_change
    kpiCards.value[3].value = formatMoney(kpi.total_purchases)
    kpiCards.value[3].yoy = null
    kpiCards.value[4].value = kpi.avg_turnover_days != null ? kpi.avg_turnover_days.toFixed(1) + '天' : '-'
    kpiCards.value[4].yoy = null
    kpiCards.value[5].value = kpi.avg_inventory_sales_ratio != null ? kpi.avg_inventory_sales_ratio.toFixed(2) : '-'
    kpiCards.value[5].yoy = null
    kpiCards.value[6].value = kpi.no_sales_count ?? '-'
    kpiCards.value[6].yoy = null
    kpiCards.value[7].value = kpi.near_expiry_count ?? '-'
    kpiCards.value[7].yoy = null

    insights.value = insightRes.data?.insights || []
  } catch (e) {
    ElMessage.error('加载数据失败: ' + (e.response?.data?.message || e.message))
  } finally {
    loading.value = false
  }
}

async function runCalculate() {
  calculating.value = true
  try {
    await calculateV2(filterForm.projectId, filterForm.period)
    ElMessage.success('V2计算完成')
    await loadData()
  } catch (e) {
    ElMessage.error('计算失败: ' + (e.response?.data?.message || e.message))
  } finally {
    calculating.value = false
  }
}

onMounted(async () => {
  try {
    const res = await getProjectList({ page: 1, page_size: 100 })
    projectList.value = res.data || []
  } catch { /* ignore */ }
})
</script>

<style scoped>
.filter-card { margin-bottom: 20px; }
.kpi-row { margin-bottom: 20px; }
.kpi-card {
  text-align: center;
  border-radius: 8px;
  transition: transform 0.3s;
}
.kpi-card:hover { transform: translateY(-2px); }
.kpi-label { font-size: 12px; color: #909399; margin-bottom: 6px; }
.kpi-value { font-size: 20px; font-weight: 700; }
.kpi-yoy { font-size: 11px; margin-top: 4px; }
.insight-card { margin-bottom: 20px; }
.section-title { font-weight: 600; font-size: 15px; }
.insight-item { padding: 8px 0; border-bottom: 1px solid #f0f0f0; font-size: 13px; }
.insight-item:last-child { border-bottom: none; }
.insight-action { color: #409eff; font-size: 12px; margin-left: 4px; }
</style>
