/**
 * 智审慧计 - 认证API
 */
import request from './request'

// 用户登录
export function login(data) {
  return request.post('/auth/login', data)
}

// 获取当前用户信息
export function getUserInfo() {
  return request.get('/auth/me')
}

// 刷新Token
export function refreshToken(refresh_token) {
  return request.post('/auth/refresh', { refresh_token })
}

// 用户登出
export function logout() {
  return request.post('/auth/logout')
}
