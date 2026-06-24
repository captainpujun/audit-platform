/**
 * 分页组合式函数
 * 封装通用分页逻辑
 */
import { ref, reactive, computed } from 'vue'

/**
 * 分页 composable
 * @param {Function} fetchFn - 数据获取函数，接收 (params) => Promise<{data, total}>
 * @param {Object} options - 配置选项
 * @returns {Object} 分页状态和方法
 */
export function usePagination(fetchFn, options = {}) {
  const {
    defaultPageSize = 20,
    defaultPage = 1,
    pageSizes = [10, 20, 50, 100]
  } = options

  const loading = ref(false)
  const dataList = ref([])
  const total = ref(0)

  const pagination = reactive({
    page: defaultPage,
    pageSize: defaultPageSize,
    pageSizes
  })

  /** 总页数 */
  const totalPages = computed(() => Math.ceil(total.value / pagination.pageSize))

  /**
   * 加载数据
   * @param {Object} extraParams - 额外查询参数
   */
  async function loadData(extraParams = {}) {
    if (loading.value) return

    loading.value = true
    try {
      const params = {
        page: pagination.page,
        page_size: pagination.pageSize,
        ...extraParams
      }
      const res = await fetchFn(params)
      dataList.value = res.data || res.items || []
      total.value = res.total || 0
    } catch (error) {
      console.error('加载数据失败:', error)
      dataList.value = []
      total.value = 0
      throw error
    } finally {
      loading.value = false
    }
  }

  /**
   * 页码变化
   */
  function handlePageChange(page) {
    pagination.page = page
    loadData()
  }

  /**
   * 每页条数变化
   */
  function handleSizeChange(size) {
    pagination.pageSize = size
    pagination.page = 1
    loadData()
  }

  /**
   * 刷新当前页
   */
  function refresh() {
    loadData()
  }

  /**
   * 重置到第一页
   */
  function reset() {
    pagination.page = 1
    loadData()
  }

  return {
    loading,
    dataList,
    total,
    pagination,
    totalPages,
    loadData,
    handlePageChange,
    handleSizeChange,
    refresh,
    reset
  }
}
