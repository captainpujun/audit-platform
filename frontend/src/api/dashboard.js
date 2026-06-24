/**
 * 智审慧计 - 工作台API
 */
import request from './request'

// 获取工作台统计数据
export function getDashboardStats() {
  return request({ url: '/dashboard/stats', method: 'get' })
}

// 获取最近项目
export function getRecentProjects(limit = 5) {
  return request({ url: '/dashboard/recent-projects', method: 'get', params: { limit } })
}

// 获取风险分布
export function getRiskDistribution() {
  return request({ url: '/dashboard/risk-distribution', method: 'get' })
}

// 获取待办事项
export function getPendingItems(limit = 5) {
  return request({ url: '/dashboard/pending-items', method: 'get', params: { limit } })
}

// 获取AI分析动态
export function getAiActivities(limit = 5) {
  return request({ url: '/dashboard/ai-activities', method: 'get', params: { limit } })
}
