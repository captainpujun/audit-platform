/**
 * 权限检查组合式函数
 * 封装RBAC权限判断逻辑
 */
import { computed } from 'vue'
import { useUserStore } from '@/stores/user'

/**
 * 权限检查 composable
 * @returns {Object} 权限检查方法
 */
export function usePermission() {
  const userStore = useUserStore()

  /** 当前用户角色列表 */
  const roles = computed(() => userStore.roles || [])

  /** 当前用户权限列表 */
  const permissions = computed(() => userStore.permissions || [])

  /** 是否为管理员（角色admin 或 权限通配符*） */
  const isAdmin = computed(() => roles.value.includes('admin') || permissions.value.includes('*'))

  /**
   * 检查是否拥有指定角色
   * @param {string|string[]} roleNames - 角色名或角色名数组
   * @returns {boolean}
   */
  function hasRole(roleNames) {
    if (isAdmin.value) return true
    const list = Array.isArray(roleNames) ? roleNames : [roleNames]
    return list.some(r => roles.value.includes(r))
  }

  /**
   * 检查是否拥有指定权限
   * @param {string|string[]} permNames - 权限标识或权限标识数组
   * @returns {boolean}
   */
  function hasPermission(permNames) {
    if (isAdmin.value) return true
    const list = Array.isArray(permNames) ? permNames : [permNames]
    return list.some(p => permissions.value.includes(p))
  }

  /**
   * 检查是否拥有任一权限
   * @param {string[]} permNames - 权限标识数组
   * @returns {boolean}
   */
  function hasAnyPermission(permNames) {
    return hasPermission(permNames)
  }

  /**
   * 检查是否拥有全部权限
   * @param {string[]} permNames - 权限标识数组
   * @returns {boolean}
   */
  function hasAllPermissions(permNames) {
    if (isAdmin.value) return true
    if (permissions.value.includes('*')) return true
    return permNames.every(p => permissions.value.includes(p))
  }

  return {
    roles,
    permissions,
    isAdmin,
    hasRole,
    hasPermission,
    hasAnyPermission,
    hasAllPermissions
  }
}
