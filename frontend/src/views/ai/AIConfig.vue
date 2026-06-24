<template>
  <div class="ai-config">
    <div class="page-header">
      <h2>AI配置</h2>
    </div>

    <el-row :gutter="20">
      <el-col :span="16">
        <!-- 模型配置 -->
        <el-card shadow="never" class="config-card">
          <template #header>模型配置</template>
          <el-form label-width="120px">
            <el-form-item label="默认模型">
              <el-select v-model="config.defaultModel" style="width: 100%">
                <el-option
                  v-for="m in availableModels"
                  :key="m"
                  :label="m"
                  :value="m"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="Temperature">
              <el-slider v-model="config.temperature" :min="0" :max="2" :step="0.1" show-input />
            </el-form-item>
            <el-form-item label="最大Token数">
              <el-input-number v-model="config.maxTokens" :min="256" :max="128000" :step="256" />
            </el-form-item>
          </el-form>
        </el-card>

        <!-- Provider配置 -->
        <el-card shadow="never" class="config-card">
          <template #header>
            <div class="card-header">
              <span>Provider状态</span>
              <el-button size="small" @click="loadProviders">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>
          <el-table :data="providers" stripe v-loading="providersLoading">
            <el-table-column prop="name" label="Provider" width="150" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'healthy' ? 'success' : 'danger'" size="small">
                  {{ row.status === 'healthy' ? '正常' : '异常' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="models" label="可用模型">
              <template #default="{ row }">
                <span>{{ Array.isArray(row.models) ? row.models.join(', ') : row.models }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="latency" label="延迟" width="100">
              <template #default="{ row }">
                {{ row.latency ? row.latency + 'ms' : '-' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="checkHealth(row)">检测</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!providersLoading && !providers.length" description="暂无Provider数据" :image-size="60" />
        </el-card>
      </el-col>

      <el-col :span="8">
        <!-- 使用统计 -->
        <el-card shadow="never" class="config-card">
          <template #header>
            <div class="card-header">
              <span>使用统计</span>
              <el-button size="small" @click="loadStats">
                <el-icon><Refresh /></el-icon>
              </el-button>
            </div>
          </template>
          <div class="stats-list" v-loading="statsLoading">
            <div class="stat-item">
              <span class="stat-label">总调用次数</span>
              <span class="stat-value">{{ formatNum(stats.total_calls) }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">总Token消耗</span>
              <span class="stat-value">{{ formatTokens(stats.total_tokens) }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">总费用</span>
              <span class="stat-value">${{ (stats.total_cost || 0).toFixed(2) }}</span>
            </div>
          </div>
        </el-card>

        <!-- AI网关状态 -->
        <el-card shadow="never" class="config-card">
          <template #header>
            <div class="card-header">
              <span>AI网关状态</span>
              <el-button size="small" :loading="healthLoading" @click="checkGatewayHealth">检测</el-button>
            </div>
          </template>
          <div v-if="gatewayHealth" class="health-info">
            <el-tag :type="gatewayHealth.status === 'healthy' ? 'success' : 'danger'" size="large">
              {{ gatewayHealth.status === 'healthy' ? '网关正常' : '网关异常' }}
            </el-tag>
            <p v-if="gatewayHealth.error" class="health-error">{{ gatewayHealth.error }}</p>
          </div>
          <el-empty v-else description="点击检测按钮检查网关状态" :image-size="40" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getModels, getProviders, checkProviderHealth, getUsageStats } from '@/api/ai'
import request from '@/api/request'

const config = reactive({
  defaultModel: 'gpt-4o',
  temperature: 0.7,
  maxTokens: 4096,
})

const availableModels = ref(['gpt-4o', 'gpt-4o-mini', 'claude-3-5-sonnet-20241022', 'qwen2.5:14b'])
const providers = ref([])
const providersLoading = ref(false)
const stats = ref({ total_calls: 0, total_tokens: 0, total_cost: 0 })
const statsLoading = ref(false)
const gatewayHealth = ref(null)
const healthLoading = ref(false)

async function loadModels() {
  try {
    const res = await getModels()
    if (res && res.data) {
      const data = res.data
      if (data.models && typeof data.models === 'object') {
        const flat = Object.values(data.models).flat()
        if (flat.length) availableModels.value = flat
      }
    }
  } catch {
    // 使用默认列表
  }
}

async function loadProviders() {
  providersLoading.value = true
  try {
    const res = await getProviders()
    if (res && res.data) {
      const data = res.data
      if (Array.isArray(data.providers)) {
        providers.value = data.providers
      } else if (Array.isArray(data)) {
        providers.value = data
      }
    }
  } catch (e) {
    console.error('加载Provider失败:', e)
  } finally {
    providersLoading.value = false
  }
}

async function loadStats() {
  statsLoading.value = true
  try {
    const res = await getUsageStats()
    if (res && res.data) {
      stats.value = res.data
    }
  } catch (e) {
    console.error('加载统计失败:', e)
  } finally {
    statsLoading.value = false
  }
}

async function checkHealth(row) {
  try {
    const res = await checkProviderHealth(row.name.toLowerCase())
    if (res && res.data) {
      row.status = res.data.status || 'healthy'
      ElMessage.success(`${row.name} 连接正常`)
    }
  } catch {
    row.status = 'unhealthy'
    ElMessage.error(`${row.name} 连接失败`)
  }
}

async function checkGatewayHealth() {
  healthLoading.value = true
  try {
    const res = await request.get('/ai/health')
    if (res && res.data) {
      gatewayHealth.value = res.data
    }
  } catch (e) {
    gatewayHealth.value = { status: 'unhealthy', error: e.message || '连接失败' }
  } finally {
    healthLoading.value = false
  }
}

function formatNum(n) {
  if (!n) return '0'
  if (n >= 10000) return (n / 10000).toFixed(1) + '万'
  return n.toLocaleString()
}

function formatTokens(n) {
  if (!n) return '0'
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K'
  return n.toString()
}

onMounted(() => {
  loadModels()
  loadProviders()
  loadStats()
})
</script>

<style scoped>
.ai-config { min-height: 100%; }
.page-header { margin-bottom: 20px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #303133; }
.config-card { margin-bottom: 16px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.stats-list { display: flex; flex-direction: column; gap: 16px; }
.stat-item { display: flex; justify-content: space-between; align-items: center; }
.stat-label { font-size: 13px; color: #909399; }
.stat-value { font-size: 16px; font-weight: 600; color: #303133; }
.health-info { text-align: center; padding: 12px 0; }
.health-error { margin-top: 8px; font-size: 12px; color: #f56c6c; }
</style>
