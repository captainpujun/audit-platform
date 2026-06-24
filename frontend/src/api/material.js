/**
 * 智审慧计 - 审计资料API
 */
import request from './request'

// ==================== 账套管理 ====================

// 获取账套列表
export function getLedgerList(params) {
  return request.get('/audit-material/ledgers', { params })
}

// 获取账套详情
export function getLedgerDetail(id) {
  return request.get(`/audit-material/ledgers/${id}`)
}

// 创建账套
export function createLedger(data) {
  return request.post('/audit-material/ledgers', data)
}

// 更新账套
export function updateLedger(id, data) {
  return request.put(`/audit-material/ledgers/${id}`, data)
}

// 删除账套
export function deleteLedger(id) {
  return request.delete(`/audit-material/ledgers/${id}`)
}

// ==================== 凭证管理 ====================

// 获取凭证列表
export function getVoucherList(params) {
  return request.get('/audit-material/vouchers', { params })
}

// 获取凭证详情
export function getVoucherDetail(id) {
  return request.get(`/audit-material/vouchers/${id}`)
}

// 智能抽凭
export function smartSampleVouchers(projectId, params) {
  return request.post('/audit-material/vouchers/smart-sample', null, {
    params: { project_id: projectId, ...params },
  })
}

// ==================== 附件管理 ====================

// 获取附件列表
export function getAttachmentList(params) {
  return request.get('/audit-material/attachments', { params })
}

// 上传附件
export function uploadAttachment(data, onProgress) {
  return request.post('/audit-material/attachments', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: onProgress,
  })
}

// 下载附件
export function downloadAttachment(id) {
  return request.get(`/audit-material/attachments/${id}/download`, {
    responseType: 'blob',
  })
}

// 删除附件
export function deleteAttachment(id) {
  return request.delete(`/audit-material/attachments/${id}`)
}
