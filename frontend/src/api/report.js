/**
 * 智审慧计 - 报告生成API
 */
import request from './request'

// ==================== 报告模板 ====================

// 获取报告模板列表
export function getReportTemplates(params) {
  return request.get('/report/templates', { params })
}

// 获取模板类型列表
export function getTemplateTypes() {
  return request.get('/report/templates/types')
}

// 获取模板详情
export function getReportTemplateDetail(id) {
  return request.get(`/report/templates/${id}`)
}

// 创建报告模板
export function createReportTemplate(data) {
  return request.post('/report/templates', data)
}

// 更新报告模板
export function updateReportTemplate(id, data) {
  return request.put(`/report/templates/${id}`, data)
}

// 删除报告模板
export function deleteReportTemplate(id) {
  return request.delete(`/report/templates/${id}`)
}

// 预览模板
export function previewTemplate(id) {
  return request.get(`/report/templates/${id}/preview`)
}

// 获取模板变量
export function getTemplateVariables(type) {
  return request.get(`/report/generate/variables/${type}`)
}

// 自动填充报告数据
export function getAutoData(templateType, params) {
  return request.get(`/report/generate/auto-data/${templateType}`, { params })
}

// ==================== 报告生成 ====================

// 生成报告
export function generateReport(data) {
  return request.post('/report/generate', data)
}

// ==================== 已生成报告 ====================

// 获取报告列表
export function getReports(params) {
  return request.get('/report/reports', { params })
}

// 获取报告详情
export function getReportDetail(id) {
  return request.get(`/report/reports/${id}`)
}

// 更新报告状态
export function updateReportStatus(id, status) {
  return request.put(`/report/reports/${id}/status`, null, { params: { status } })
}

// 删除报告
export function deleteReport(id) {
  return request.delete(`/report/reports/${id}`)
}

// 导出报告
export function exportReport(id, format) {
  return request.get(`/report/reports/${id}/export`, { params: { format }, responseType: 'blob' })
}

// 重新生成报告
export function regenerateReport(id, data) {
  return request.post(`/report/reports/${id}/regenerate`, data)
}

// 报告统计
export function getReportStatistics(params) {
  return request.get('/report/statistics', { params })
}
