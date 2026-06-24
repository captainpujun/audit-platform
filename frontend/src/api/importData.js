/**
 * 智审慧计 - 数据导入API
 */
import request from './request'

// 获取导入模板列表
export function getImportTemplates() {
  return request.get('/import/templates')
}

// 预览导入数据
export function previewImport(formData) {
  return request.post('/import/preview', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// 执行数据导入
export function executeImport(formData) {
  return request.post('/import/execute', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
