/**
 * 数据导出工具
 * 支持导出CSV、JSON格式
 */

/**
 * 导出为CSV文件
 * @param {Array} data - 数据数组
 * @param {Array} columns - 列配置 [{key, title}]
 * @param {string} filename - 文件名
 */
export function exportCSV(data, columns, filename = 'export.csv') {
  if (!data || !data.length) return

  // BOM头，解决中文乱码
  const BOM = '\uFEFF'
  const header = columns.map(col => `"${col.title}"`).join(',')
  const rows = data.map(row =>
    columns.map(col => {
      let val = row[col.key]
      if (val == null) val = ''
      val = String(val).replace(/"/g, '""')
      return `"${val}"`
    }).join(',')
  )

  const csv = BOM + [header, ...rows].join('\n')
  downloadBlob(csv, filename, 'text/csv;charset=utf-8')
}

/**
 * 导出为JSON文件
 * @param {Array|Object} data - 数据
 * @param {string} filename - 文件名
 */
export function exportJSON(data, filename = 'export.json') {
  const json = JSON.stringify(data, null, 2)
  downloadBlob(json, filename, 'application/json')
}

/**
 * 导出表格数据为Excel（简易CSV格式，可用Excel打开）
 * @param {Array} data - 数据数组
 * @param {Array} columns - 列配置
 * @param {string} filename - 文件名
 * @param {string} sheetName - 工作表名
 */
export function exportExcel(data, columns, filename = 'export.xls', sheetName = 'Sheet1') {
  if (!data || !data.length) return

  const header = columns.map(col => `<th>${col.title}</th>`).join('')
  const rows = data.map(row =>
    '<tr>' + columns.map(col => `<td>${row[col.key] ?? ''}</td>`).join('') + '</tr>'
  ).join('')

  const html = `
    <html xmlns:o="urn:schemas-microsoft-com:office:office"
          xmlns:x="urn:schemas-microsoft-com:office:excel"
          xmlns="http://www.w3.org/TR/REC-html40">
    <head><meta charset="utf-8"></head>
    <body>
      <table border="1">
        <thead><tr>${header}</tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </body>
    </html>
  `

  downloadBlob(html, filename, 'application/vnd.ms-excel')
}

/**
 * 打印当前页面
 */
export function printPage() {
  window.print()
}

/**
 * 创建Blob并触发下载
 * @param {string} content - 文件内容
 * @param {string} filename - 文件名
 * @param {string} mimeType - MIME类型
 */
function downloadBlob(content, filename, mimeType) {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
