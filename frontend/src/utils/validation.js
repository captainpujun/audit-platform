/**
 * 表单验证规则工具
 * Element Plus 表单验证规则集合
 */

/** 必填项验证 */
export const required = (message = '此项为必填项', trigger = 'blur') => ({
  required: true,
  message,
  trigger
})

/** 必选项验证（下拉框等） */
export const requiredSelect = (message = '请选择') => required(message, 'change')

/** 字符串长度范围 */
export const lengthRange = (min, max, message) => ({
  min,
  max,
  message: message || `长度应为 ${min} 到 ${max} 个字符`,
  trigger: 'blur'
})

/** 手机号验证 */
export const phone = {
  pattern: /^1[3-9]\d{9}$/,
  message: '请输入正确的手机号码',
  trigger: 'blur'
}

/** 邮箱验证 */
export const email = {
  type: 'email',
  message: '请输入正确的邮箱地址',
  trigger: 'blur'
}

/** 身份证号验证 */
export const idCard = {
  pattern: /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/,
  message: '请输入正确的身份证号码',
  trigger: 'blur'
}

/** 数字验证 */
export const number = {
  type: 'number',
  message: '请输入数字',
  trigger: 'blur',
  transform: (val) => Number(val)
}

/** 正整数验证 */
export const positiveInteger = {
  pattern: /^[1-9]\d*$/,
  message: '请输入正整数',
  trigger: 'blur'
}

/** 非负数验证 */
export const nonNegative = {
  validator: (rule, value, callback) => {
    if (value != null && value < 0) {
      callback(new Error('不能为负数'))
    } else {
      callback()
    }
  },
  trigger: 'blur'
}

/** 百分比验证 (0-100) */
export const percentage = {
  validator: (rule, value, callback) => {
    if (value != null && (value < 0 || value > 100)) {
      callback(new Error('请输入0-100之间的数值'))
    } else {
      callback()
    }
  },
  trigger: 'blur'
}

/** URL验证 */
export const url = {
  type: 'url',
  message: '请输入正确的URL地址',
  trigger: 'blur'
}

/** 日期验证（不能晚于今天） */
export const notFutureDate = {
  validator: (rule, value, callback) => {
    if (value && new Date(value) > new Date()) {
      callback(new Error('日期不能晚于今天'))
    } else {
      callback()
    }
  },
  trigger: 'change'
}

/**
 * 结束日期必须晚于开始日期
 * @param {string} startField - 开始日期字段名
 * @returns {Object}
 */
export function endDateAfterStart(startField = 'start_date') {
  return {
    validator: (rule, value, callback) => {
      const form = rule.form || {}
      if (value && form[startField] && new Date(value) <= new Date(form[startField])) {
        callback(new Error('结束日期必须晚于开始日期'))
      } else {
        callback()
      }
    },
    trigger: 'change'
  }
}

/**
 * 密码强度验证（至少包含大小写字母和数字，8位以上）
 */
export const strongPassword = {
  pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{8,}$/,
  message: '密码需8位以上，包含大小写字母和数字',
  trigger: 'blur'
}

/**
 * 确认密码验证
 * @param {Function} getFormData - 获取表单数据的函数
 * @returns {Object}
 */
export function confirmPassword(getFormData) {
  return {
    validator: (rule, value, callback) => {
      const formData = getFormData()
      if (value !== formData.password) {
        callback(new Error('两次输入的密码不一致'))
      } else {
        callback()
      }
    },
    trigger: 'blur'
  }
}
