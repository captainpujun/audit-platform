/**
 * 智审慧计 - 异常告警API
 */
import request from './request'

// ==================== 告警规则 ====================

// 获取告警规则列表
export function getAlertRules(params) {
  return request.get('/alert/rules', { params })
}

// 获取告警规则详情
export function getAlertRuleDetail(id) {
  return request.get(`/alert/rules/${id}`)
}

// 创建告警规则
export function createAlertRule(data) {
  return request.post('/alert/rules', data)
}

// 更新告警规则
export function updateAlertRule(id, data) {
  return request.put(`/alert/rules/${id}`, data)
}

// 删除告警规则
export function deleteAlertRule(id) {
  return request.delete(`/alert/rules/${id}`)
}

// 测试告警规则
export function testAlertRule(id, testData) {
  return request.post(`/alert/rules/${id}/test`, testData)
}

// ==================== 告警记录 ====================

// 获取告警记录列表
export function getAlertRecords(params) {
  return request.get('/alert/records', { params })
}

// 获取告警记录详情
export function getAlertRecordDetail(id) {
  return request.get(`/alert/records/${id}`)
}

// 确认告警
export function acknowledgeAlert(id) {
  return request.post(`/alert/records/${id}/acknowledge`)
}

// 忽略告警
export function ignoreAlert(id) {
  return request.post(`/alert/records/${id}/ignore`)
}

// 获取告警统计
export function getAlertStatistics(params) {
  return request.get('/alert/statistics', { params })
}

// ==================== 站内通知 ====================

// 获取通知列表
export function getNotifications(params) {
  return request.get('/alert/notifications', { params })
}

// 获取未读通知数量
export function getUnreadCount() {
  return request.get('/alert/notifications/unread-count')
}

// 标记单条通知已读
export function markRead(id) {
  return request.put(`/alert/notifications/${id}/read`)
}

// 标记所有通知已读
export function markAllRead() {
  return request.put('/alert/notifications/read-all')
}
