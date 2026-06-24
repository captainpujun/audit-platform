/**
 * 本地存储工具
 * 封装 localStorage，支持过期时间和JSON序列化
 */

const PREFIX = 'audit_platform_'

/**
 * 本地存储工具类
 */
export const storage = {
  /**
   * 设置存储
   * @param {string} key - 键名
   * @param {*} value - 值
   * @param {number} expires - 过期时间（毫秒），0表示永不过期
   */
  set(key, value, expires = 0) {
    const data = {
      value,
      timestamp: Date.now(),
      expires: expires > 0 ? expires : 0
    }
    try {
      localStorage.setItem(PREFIX + key, JSON.stringify(data))
    } catch (e) {
      console.error('存储写入失败:', e)
    }
  },

  /**
   * 获取存储
   * @param {string} key - 键名
   * @param {*} defaultValue - 默认值
   * @returns {*}
   */
  get(key, defaultValue = null) {
    try {
      const raw = localStorage.getItem(PREFIX + key)
      if (!raw) return defaultValue

      const data = JSON.parse(raw)

      // 检查是否过期
      if (data.expires > 0 && Date.now() - data.timestamp > data.expires) {
        this.remove(key)
        return defaultValue
      }

      return data.value
    } catch (e) {
      console.error('存储读取失败:', e)
      return defaultValue
    }
  },

  /**
   * 移除存储
   * @param {string} key - 键名
   */
  remove(key) {
    localStorage.removeItem(PREFIX + key)
  },

  /**
   * 清空所有带前缀的存储
   */
  clear() {
    const keys = Object.keys(localStorage)
    keys.forEach(key => {
      if (key.startsWith(PREFIX)) {
        localStorage.removeItem(key)
      }
    })
  },

  /**
   * 检查键是否存在且未过期
   * @param {string} key - 键名
   * @returns {boolean}
   */
  has(key) {
    return this.get(key) !== null
  }
}

/**
 * 会话存储工具类（页面关闭即清除）
 */
export const sessionStorage = {
  set(key, value) {
    try {
      window.sessionStorage.setItem(PREFIX + key, JSON.stringify(value))
    } catch (e) {
      console.error('会话存储写入失败:', e)
    }
  },

  get(key, defaultValue = null) {
    try {
      const raw = window.sessionStorage.getItem(PREFIX + key)
      return raw ? JSON.parse(raw) : defaultValue
    } catch (e) {
      return defaultValue
    }
  },

  remove(key) {
    window.sessionStorage.removeItem(PREFIX + key)
  },

  clear() {
    const keys = Object.keys(window.sessionStorage)
    keys.forEach(key => {
      if (key.startsWith(PREFIX)) {
        window.sessionStorage.removeItem(key)
      }
    })
  }
}
