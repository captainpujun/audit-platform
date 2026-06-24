/**
 * 智审慧计 - 审计底稿API
 */
import request from './request'

// ==================== 底稿管理 ====================

// 获取底稿列表
export function getWorkpaperList(params) {
  return request.get('/audit-workpaper/workpapers', { params })
}

// 获取底稿详情
export function getWorkpaperDetail(id) {
  return request.get(`/audit-workpaper/workpapers/${id}`)
}

// 创建底稿
export function createWorkpaper(data) {
  return request.post('/audit-workpaper/workpapers', data)
}

// 更新底稿
export function updateWorkpaper(id, data) {
  return request.put(`/audit-workpaper/workpapers/${id}`, data)
}

// 删除底稿
export function deleteWorkpaper(id) {
  return request.delete(`/audit-workpaper/workpapers/${id}`)
}

// ==================== 底稿复核 ====================

// 获取待复核列表
export function getReviewList(params) {
  return request.get('/audit-workpaper/workpapers/review/pending', { params })
}

// 提交复核
export function submitReview(id, data) {
  return request.post(`/audit-workpaper/workpapers/${id}/review`, data)
}

// 复核通过
export function approveReview(id, data) {
  return request.post(`/audit-workpaper/workpapers/${id}/approve`, data)
}

// 复核退回
export function rejectReview(id, data) {
  return request.post(`/audit-workpaper/workpapers/${id}/reject`, data)
}

// ==================== 底稿模板 ====================

// 获取模板列表
export function getTemplateList(params) {
  return request.get('/audit-workpaper/templates', { params })
}

// 获取模板详情
export function getTemplateDetail(id) {
  return request.get(`/audit-workpaper/templates/${id}`)
}

// 根据模板创建底稿
export function createFromTemplate(templateId, data) {
  return request.post(`/audit-workpaper/templates/${templateId}/create`, data)
}
