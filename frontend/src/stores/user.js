/**
 * 智审慧计 - 用户状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, getUserInfo as getUserInfoApi, logout as logoutApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref(localStorage.getItem('access_token') || '')
  const refreshToken = ref(localStorage.getItem('refresh_token') || '')
  const userInfo = ref(null)
  const permissions = ref([])

  // 计算属性
  const isLoggedIn = computed(() => !!token.value)
  const username = computed(() => userInfo.value?.username || '')
  const firmId = computed(() => userInfo.value?.firm_id || null)

  // 登录
  async function login(loginData) {
    try {
      const res = await loginApi(loginData)
      const { access_token, refresh_token } = res.data

      token.value = access_token
      refreshToken.value = refresh_token

      localStorage.setItem('access_token', access_token)
      localStorage.setItem('refresh_token', refresh_token)

      // 获取用户信息
      await getUserInfo()

      return res
    } catch (error) {
      throw error
    }
  }

  // 获取用户信息
  async function getUserInfo() {
    try {
      const res = await getUserInfoApi()
      userInfo.value = res.data
      permissions.value = res.data?.permissions || []
      return res
    } catch (error) {
      throw error
    }
  }

  // 登出
  async function logout() {
    try {
      await logoutApi()
    } finally {
      resetState()
    }
  }

  // 重置状态
  function resetState() {
    token.value = ''
    refreshToken.value = ''
    userInfo.value = null
    permissions.value = []
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  // 检查权限
  function hasPermission(permission) {
    if (permissions.value.includes('*')) return true
    return permissions.value.includes(permission)
  }

  return {
    token,
    refreshToken,
    userInfo,
    permissions,
    isLoggedIn,
    username,
    firmId,
    login,
    getUserInfo,
    logout,
    resetState,
    hasPermission,
  }
})
