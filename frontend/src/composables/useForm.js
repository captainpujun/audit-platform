/**
 * 表单通用组合式函数
 * 封装表单提交、验证、重置等通用逻辑
 */
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'

/**
 * 表单 composable
 * @param {Object} options - 配置选项
 * @returns {Object} 表单状态和方法
 */
export function useForm(options = {}) {
  const {
    defaultValues = {},
    submitFn = null,
    successMessage = '操作成功',
    errorMessage = '操作失败'
  } = options

  const loading = ref(false)
  const formRef = ref(null)
  const formData = reactive({ ...defaultValues })

  /**
   * 重置表单数据
   */
  function resetForm() {
    Object.keys(defaultValues).forEach(key => {
      formData[key] = defaultValues[key]
    })
    if (formRef.value) {
      formRef.value.clearValidate()
    }
  }

  /**
   * 设置表单数据
   * @param {Object} data - 数据对象
   */
  function setFormData(data) {
    Object.keys(data).forEach(key => {
      if (key in formData) {
        formData[key] = data[key]
      }
    })
  }

  /**
   * 验证表单
   * @returns {Promise<boolean>}
   */
  async function validate() {
    if (!formRef.value) return true
    try {
      await formRef.value.validate()
      return true
    } catch {
      return false
    }
  }

  /**
   * 提交表单
   * @param {Function} fn - 提交函数（可选，覆盖配置中的submitFn）
   * @returns {Promise<any>}
   */
  async function handleSubmit(fn) {
    const submitAction = fn || submitFn
    if (!submitAction) {
      console.warn('未配置提交函数')
      return
    }

    const isValid = await validate()
    if (!isValid) return

    loading.value = true
    try {
      const result = await submitAction({ ...formData })
      ElMessage.success(successMessage)
      return result
    } catch (error) {
      ElMessage.error(error.message || errorMessage)
      throw error
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    formRef,
    formData,
    resetForm,
    setFormData,
    validate,
    handleSubmit
  }
}
