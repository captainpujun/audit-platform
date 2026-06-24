/**
 * 智审慧计 - 审计项目API
 */
import request from './request'

// ==================== 项目管理 ====================

// 获取项目列表
export function getProjectList(params) {
  return request.get('/audit-project/projects', { params })
}

// 获取项目详情
export function getProjectDetail(id) {
  return request.get(`/audit-project/projects/${id}`)
}

// 创建项目
export function createProject(data) {
  return request.post('/audit-project/projects', data)
}

// 更新项目
export function updateProject(id, data) {
  return request.put(`/audit-project/projects/${id}`, data)
}

// 删除项目
export function deleteProject(id) {
  return request.delete(`/audit-project/projects/${id}`)
}

// ==================== 项目成员 ====================

// 获取项目成员列表
export function getProjectMembers(projectId) {
  return request.get(`/audit-project/projects/${projectId}/members`)
}

// 添加项目成员
export function addProjectMember(projectId, data) {
  return request.post(`/audit-project/projects/${projectId}/members`, data)
}

// 移除项目成员
export function removeProjectMember(projectId, memberId) {
  return request.delete(`/audit-project/projects/${projectId}/members/${memberId}`)
}

// ==================== 风险评估 ====================

// 获取风险评估列表
export function getRiskAssessments(params) {
  return request.get('/audit-project/risk-assessments', { params })
}

// 获取风险评估详情
export function getRiskAssessmentDetail(id) {
  return request.get(`/audit-project/risk-assessments/${id}`)
}

// 创建风险评估
export function createRiskAssessment(data) {
  return request.post('/audit-project/risk-assessments', data)
}

// 更新风险评估
export function updateRiskAssessment(id, data) {
  return request.put(`/audit-project/risk-assessments/${id}`, data)
}
