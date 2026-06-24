/**
 * 智审慧计 - AI请求API封装
 * 统一封装所有AI相关请求，前端新增AI功能无需重构原有页面
 */
import request from './request'
import axios from 'axios'

// AI网关请求实例
const aiRequest = axios.create({
  baseURL: '/ai-api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
aiRequest.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  // 添加用户ID
  const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
  if (userInfo.id) {
    config.headers['X-User-Id'] = userInfo.id
  }
  return config
})

// ==================== 对话接口 ====================

// 对话补全
export function chatCompletion(data) {
  return aiRequest.post('/chat/completions', data)
}

// 创建对话
export function createConversation(data) {
  return aiRequest.post('/chat/conversations', data)
}

// 获取对话信息
export function getConversation(conversationId) {
  return aiRequest.get(`/chat/conversations/${conversationId}`)
}

// ==================== 模型管理 ====================

// 获取模型列表
export function getModels() {
  return aiRequest.get('/models/list')
}

// 获取提供商列表
export function getProviders() {
  return aiRequest.get('/models/providers')
}

// 健康检查
export function checkProviderHealth(provider) {
  return aiRequest.post(`/models/providers/${provider}/health`)
}

// 获取使用统计
export function getUsageStats() {
  return aiRequest.get('/models/usage')
}

// ==================== 业务AI接口 ====================

// 风险评估AI分析
export function aiRiskAssessment(projectId, data) {
  return request.post(`/audit-project/risk-assessments/${projectId}/ai-analyze`, data)
}

// 凭证AI分析
export function aiAnalyzeVoucher(voucherId) {
  return request.post(`/audit-material/voucher/${voucherId}/ai-analyze`)
}

// 智能抽凭
export function aiSmartSample(projectId, params) {
  return request.post(`/audit-material/voucher/smart-sample`, null, {
    params: { project_id: projectId, ...params },
  })
}

// 底稿AI复核
export function aiReviewWorkpaper(workpaperId) {
  return request.post(`/audit-workpaper/workpapers/${workpaperId}/ai-review`)
}

// AI生成底稿
export function aiGenerateWorkpaper(workpaperId) {
  return request.post(`/audit-workpaper/workpapers/${workpaperId}/generate`)
}

// 错报AI分析
export function aiAnalyzeMisstatement(misstatementId) {
  return request.post(`/audit-rectification/misstatements/${misstatementId}/ai-analyze`)
}

// OCR识别
export function aiOCRRecognition(attachmentId) {
  return request.post(`/audit-material/attachment/${attachmentId}/ocr`)
}

// AI对话(业务)
export function aiChat(message, conversationId, projectId, model) {
  return request.post('/ai/chat', {
    message,
    conversation_id: conversationId,
    project_id: projectId,
    model: model || 'gpt-4o',
  })
}

// 获取对话列表
export function getConversations(params) {
  return request.get('/ai/conversations', { params })
}

// 获取对话消息列表
export function getConversationMessages(conversationId) {
  return request.get(`/ai/conversations/${conversationId}/messages`)
}

// 删除对话
export function deleteConversation(conversationId) {
  return request.delete(`/ai/conversations/${conversationId}`)
}

// ==================== 统一AI分析接口(AIFeatureSlot专用) ====================

// 统一AI分析（供 AIFeatureSlot 组件调用）
export function analyze(data) {
  return request.post('/ai/analyze', data)
}

// AI API 对象封装（供组件以 aiApi.xxx 方式调用）
export const aiApi = {
  analyze,
  chatCompletion,
  createConversation,
  getConversation,
  deleteConversation,
  getModels,
  getProviders,
  checkProviderHealth,
  getUsageStats,
  aiRiskAssessment,
  aiAnalyzeVoucher,
  aiSmartSample,
  aiReviewWorkpaper,
  aiGenerateWorkpaper,
  aiAnalyzeMisstatement,
  aiOCRRecognition,
  aiChat,
  getAITasks,
  createAITask,
  getAITask,
  getAIResults,
  acceptAIResult,
  rejectAIResult,
}

// ==================== AI任务管理 ====================

// 获取AI任务列表
export function getAITasks(params) {
  return request.get('/ai/tasks', { params })
}

// 创建AI任务
export function createAITask(data) {
  return request.post('/ai/tasks', data)
}

// 获取AI任务详情
export function getAITask(taskId) {
  return request.get(`/ai/tasks/${taskId}`)
}

// ==================== AI分析结果 ====================

// 获取AI分析结果列表
export function getAIResults(params) {
  return request.get('/ai/results', { params })
}

// 采纳AI分析结果
export function acceptAIResult(resultId) {
  return request.post(`/ai/results/${resultId}/accept`)
}

// 拒绝AI分析结果
export function rejectAIResult(resultId, reason) {
  return request.post(`/ai/results/${resultId}/reject`, { reason })
}
