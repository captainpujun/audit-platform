/**
 * 格式化工具函数
 * 日期、金额、文件大小等格式化
 */

/**
 * 格式化日期
 * @param {string|Date|number} date - 日期值
 * @param {string} format - 格式模板，默认 'YYYY-MM-DD'
 * @returns {string}
 */
export function formatDate(date, format = 'YYYY-MM-DD') {
  if (!date) return ''
  const d = new Date(date)
  if (isNaN(d.getTime())) return ''

  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  const seconds = String(d.getSeconds()).padStart(2, '0')

  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化日期时间
 * @param {string|Date|number} date
 * @returns {string}
 */
export function formatDateTime(date) {
  return formatDate(date, 'YYYY-MM-DD HH:mm:ss')
}

/**
 * 格式化金额（人民币）
 * @param {number} amount - 金额
 * @param {number} decimals - 小数位数，默认2
 * @returns {string}
 */
export function formatMoney(amount, decimals = 2) {
  if (amount == null || isNaN(amount)) return '¥0.00'
  const num = Number(amount)
  return '¥' + num.toFixed(decimals).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

/**
 * 格式化金额（带单位）
 * @param {number} amount - 金额（元）
 * @returns {string}
 */
export function formatMoneyWithUnit(amount) {
  if (amount == null || isNaN(amount)) return '¥0'
  const num = Number(amount)
  if (Math.abs(num) >= 100000000) {
    return '¥' + (num / 100000000).toFixed(2) + '亿'
  }
  if (Math.abs(num) >= 10000) {
    return '¥' + (num / 10000).toFixed(2) + '万'
  }
  return formatMoney(num)
}

/**
 * 格式化文件大小
 * @param {number} bytes - 字节数
 * @returns {string}
 */
export function formatFileSize(bytes) {
  if (bytes == null || bytes === 0) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  const k = 1024
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return (bytes / Math.pow(k, i)).toFixed(i === 0 ? 0 : 2) + ' ' + units[i]
}

/**
 * 格式化百分比
 * @param {number} value - 值（0-1 或 0-100）
 * @param {boolean} isDecimal - 是否为小数形式（0-1）
 * @returns {string}
 */
export function formatPercent(value, isDecimal = true) {
  if (value == null || isNaN(value)) return '0%'
  const num = isDecimal ? Number(value) * 100 : Number(value)
  return num.toFixed(1) + '%'
}

/**
 * 格式化数字（千分位）
 * @param {number} num - 数字
 * @param {number} decimals - 小数位数
 * @returns {string}
 */
export function formatNumber(num, decimals = 0) {
  if (num == null || isNaN(num)) return '0'
  return Number(num).toFixed(decimals).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

/**
 * 格式化手机号（中间4位用*替换）
 * @param {string} phone - 手机号
 * @returns {string}
 */
export function formatPhone(phone) {
  if (!phone || phone.length !== 11) return phone || ''
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

/**
 * 格式化身份证号（中间用*替换）
 * @param {string} idCard - 身份证号
 * @returns {string}
 */
export function formatIdCard(idCard) {
  if (!idCard || idCard.length < 8) return idCard || ''
  return idCard.replace(/^(.{4})(.*)(.{4})$/, '$1**********$3')
}

/**
 * 相对时间（多久前）
 * @param {string|Date|number} date
 * @returns {string}
 */
export function timeAgo(date) {
  if (!date) return ''
  const now = Date.now()
  const d = new Date(date).getTime()
  const diff = now - d

  const seconds = Math.floor(diff / 1000)
  if (seconds < 60) return '刚刚'
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes}分钟前`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}小时前`
  const days = Math.floor(hours / 24)
  if (days < 30) return `${days}天前`
  const months = Math.floor(days / 30)
  if (months < 12) return `${months}个月前`
  return `${Math.floor(months / 12)}年前`
}
