/**
 * 智审慧计 - 系统设置API
 */
import request from './request'

// ==================== 字典类型 ====================

// 获取字典类型列表
export function getDictTypeList(params) {
  return request.get('/system/dict-types', { params })
}

// 获取字典类型详情
export function getDictTypeDetail(id) {
  return request.get(`/system/dict-types/${id}`)
}

// 创建字典类型
export function createDictType(data) {
  return request.post('/system/dict-types', data)
}

// 更新字典类型
export function updateDictType(id, data) {
  return request.put(`/system/dict-types/${id}`, data)
}

// 删除字典类型
export function deleteDictType(id) {
  return request.delete(`/system/dict-types/${id}`)
}

// ==================== 字典数据 ====================

// 获取字典数据列表（按字典编码）
export function getDictDataList(dictCode, params) {
  return request.get('/system/dict-data', { params: { dict_code: dictCode, ...params } })
}

// 获取字典数据详情
export function getDictDataDetail(id) {
  return request.get(`/system/dict-data/${id}`)
}

// 创建字典数据
export function createDictData(data) {
  return request.post('/system/dict-data', data)
}

// 更新字典数据
export function updateDictData(id, data) {
  return request.put(`/system/dict-data/${id}`, data)
}

// 删除字典数据
export function deleteDictData(id) {
  return request.delete(`/system/dict-data/${id}`)
}

// ==================== 操作日志 ====================

// 获取操作日志列表（分页）
export function getOperationLogList(params) {
  return request.get('/system/operation-logs', { params })
}

// 获取操作日志详情
export function getOperationLogDetail(id) {
  return request.get(`/system/operation-logs/${id}`)
}
