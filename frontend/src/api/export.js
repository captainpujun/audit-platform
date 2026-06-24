/**
 * 智审慧计 - 数据导出API
 */
import request from './request'

// 获取导出模板列表
export function getExportTemplates() {
  return request.get('/export/templates')
}

// 获取模板列配置
export function getExportTemplateDetail(name) {
  return request.get(`/export/templates/${name}`)
}

// 生成导出文件（返回 blob）
export function generateExport(data) {
  return request.post('/export/generate', data, {
    responseType: 'blob',
  })
}
