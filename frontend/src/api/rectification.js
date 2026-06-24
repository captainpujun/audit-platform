/**
 * 智审慧计 - 错报整改API
 */
import request from './request'

// ==================== 错报台账 ====================

// 获取错报列表
export function getMisstatementList(params) {
  return request.get('/audit-rectification/misstatements', { params })
}

// 获取错报详情
export function getMisstatementDetail(id) {
  return request.get(`/audit-rectification/misstatements/${id}`)
}

// 创建错报记录
export function createMisstatement(data) {
  return request.post('/audit-rectification/misstatements', data)
}

// 更新错报记录
export function updateMisstatement(id, data) {
  return request.put(`/audit-rectification/misstatements/${id}`, data)
}

// 删除错报记录
export function deleteMisstatement(id) {
  return request.delete(`/audit-rectification/misstatements/${id}`)
}

// ==================== 整改跟踪 ====================

// 获取整改跟踪列表
export function getTrackingList(params) {
  return request.get('/audit-rectification/tracking', { params })
}

// 更新整改进度
export function updateTracking(id, data) {
  return request.put(`/audit-rectification/tracking/${id}`, data)
}

// 标记整改完成
export function completeTracking(id, data) {
  return request.post(`/audit-rectification/tracking/${id}/complete`, data)
}
