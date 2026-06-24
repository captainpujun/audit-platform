/**
 * 智审慧计 - 库存分析API
 */
import request from './request'

// ==================== 源数据管理 ====================

// 查询商品基础信息
export function getProducts(params) {
  return request.get('/inventory-analysis/source/products', { params })
}

// 上传商品基础信息Excel
export function uploadProducts(projectId, file) {
  const formData = new FormData()
  formData.append('project_id', projectId)
  formData.append('file', file)
  return request.post('/inventory-analysis/source/upload-products', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 上传进销存数据Excel
export function uploadLedger(projectId, period, file) {
  const formData = new FormData()
  formData.append('project_id', projectId)
  formData.append('period', period)
  formData.append('file', file)
  return request.post('/inventory-analysis/source/upload-ledger', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 上传效期数据Excel
export function uploadExpiry(projectId, period, file) {
  const formData = new FormData()
  formData.append('project_id', projectId)
  formData.append('period', period)
  formData.append('file', file)
  return request.post('/inventory-analysis/source/upload-expiry', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 查询进销存数据
export function getLedger(params) {
  return request.get('/inventory-analysis/source/ledger', { params })
}

// 查询效期数据
export function getExpiry(params) {
  return request.get('/inventory-analysis/source/expiry', { params })
}

// 更新供应商退换货标记
export function updateSupplierReturnable(expiryId, supplierReturnable) {
  return request.put('/inventory-analysis/source/supplier-returnable', null, {
    params: { expiry_id: expiryId, supplier_returnable: supplierReturnable },
  })
}

// ==================== 计算与分析 ====================

// 触发库存分析计算
export function calculateAnalysis(projectId, period, topN = 10) {
  return request.post('/inventory-analysis/calculate', null, {
    params: { project_id: projectId, period, top_n: topN },
  })
}

// 获取汇总统计数据
export function getSummary(projectId, period) {
  return request.get('/inventory-analysis/summary', { params: { project_id: projectId, period } })
}

// 获取明细计算结果
export function getDetail(params) {
  return request.get('/inventory-analysis/detail', { params })
}

// 获取近效期TOP产品
export function getNearExpiryTop(projectId, period) {
  return request.get('/inventory-analysis/top/near-expiry', { params: { project_id: projectId, period } })
}

// 获取慢周转TOP产品
export function getSlowMovingTop(projectId, period) {
  return request.get('/inventory-analysis/top/slow-moving', { params: { project_id: projectId, period } })
}

// 导出分析结果Excel
export function exportAnalysis(projectId, period) {
  return request.get('/inventory-analysis/export', {
    params: { project_id: projectId, period },
    responseType: 'blob',
  })
}


// ==================== V2增强分析 ====================

// V2增强计算（含同环比/供应商/采购员/SKU聚合）
export function calculateV2(projectId, period, periodsRange = 6, topN = 10) {
  return request.post('/inventory-analysis-v2/calculate', null, {
    params: { project_id: projectId, period, periods_range: periodsRange, top_n: topN },
  })
}

// 公司层核心KPI卡片（含同比）
export function getCompanyKPI(projectId, period) {
  return request.get('/inventory-analysis-v2/overview/kpi', { params: { project_id: projectId, period } })
}

// 数据总览：分品类库存余额及同环比
export function getCompanyOverview(projectId, period) {
  return request.get('/inventory-analysis-v2/company/overview', { params: { project_id: projectId, period } })
}

// 趋势分析：近N月库存/销售/周转趋势
export function getCompanyTrend(projectId, months = 6) {
  return request.get('/inventory-analysis-v2/company/trend', { params: { project_id: projectId, months } })
}

// 分析结论：问题洞察 + 行动项
export function getCompanyInsights(projectId, period) {
  return request.get('/inventory-analysis-v2/company/insights', { params: { project_id: projectId, period } })
}

// 供应商维度库存数据总览
export function getSupplierOverview(projectId, period) {
  return request.get('/inventory-analysis-v2/supplier/overview', { params: { project_id: projectId, period } })
}

// 供应商库存积压TOP
export function getSupplierBacklog(projectId, period) {
  return request.get('/inventory-analysis-v2/supplier/backlog', { params: { project_id: projectId, period } })
}

// 供应商异常库龄TOP
export function getSupplierAbnormalAge(projectId, period) {
  return request.get('/inventory-analysis-v2/supplier/abnormal-age', { params: { project_id: projectId, period } })
}

// 供应商畅销备货TOP
export function getSupplierHotSelling(projectId, period) {
  return request.get('/inventory-analysis-v2/supplier/hot-selling', { params: { project_id: projectId, period } })
}

// 单供应商库存趋势
export function getSupplierTrend(projectId, supplierName, months = 6) {
  return request.get('/inventory-analysis-v2/supplier/trend', {
    params: { project_id: projectId, supplier_name: supplierName, months },
  })
}

// 采购员业绩评估
export function getBuyerPerformance(projectId, period) {
  return request.get('/inventory-analysis-v2/buyer/performance', { params: { project_id: projectId, period } })
}

// SKU各类TOP10集合
export function getSkuTops(projectId, period, topN = 10) {
  return request.get('/inventory-analysis-v2/sku/tops', { params: { project_id: projectId, period, top_n: topN } })
}

// 单SKU库存趋势
export function getSkuTrend(projectId, productId, months = 6) {
  return request.get('/inventory-analysis-v2/sku/trend', {
    params: { project_id: projectId, product_id: productId, months },
  })
}

// 期间对比明细列表
export function getPeriodComparison(params) {
  return request.get('/inventory-analysis-v2/comparison/list', { params })
}
