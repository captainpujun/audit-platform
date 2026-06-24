/**
 * 智审慧计 - 组织管理API
 */
import request from './request'

// ==================== 部门管理 ====================

// 获取部门树
export function getDepartmentTree() {
  return request.get('/organization/departments/tree')
}

// 获取部门列表
export function getDepartmentList(params) {
  return request.get('/organization/departments', { params })
}

// 创建部门
export function createDepartment(data) {
  return request.post('/organization/departments', data)
}

// 更新部门
export function updateDepartment(id, data) {
  return request.put(`/organization/departments/${id}`, data)
}

// 删除部门
export function deleteDepartment(id) {
  return request.delete(`/organization/departments/${id}`)
}

// ==================== 人员管理 ====================

// 获取人员列表
export function getStaffList(params) {
  return request.get('/organization/staff', { params })
}

// 获取人员详情
export function getStaffDetail(id) {
  return request.get(`/organization/staff/${id}`)
}

// 创建人员
export function createStaff(data) {
  return request.post('/organization/staff', data)
}

// 更新人员
export function updateStaff(id, data) {
  return request.put(`/organization/staff/${id}`, data)
}

// 删除人员
export function deleteStaff(id) {
  return request.delete(`/organization/staff/${id}`)
}

// 重置密码
export function resetPassword(id) {
  return request.post(`/organization/staff/${id}/reset-password`)
}

// ==================== 角色管理 ====================

// 获取角色列表
export function getRoleList(params) {
  return request.get('/organization/roles', { params })
}

// 获取角色详情
export function getRoleDetail(id) {
  return request.get(`/organization/roles/${id}`)
}

// 创建角色
export function createRole(data) {
  return request.post('/organization/roles', data)
}

// 更新角色
export function updateRole(id, data) {
  return request.put(`/organization/roles/${id}`, data)
}

// 删除角色
export function deleteRole(id) {
  return request.delete(`/organization/roles/${id}`)
}

// 获取权限树
export function getPermissionTree() {
  return request.get('/organization/permissions/tree')
}
