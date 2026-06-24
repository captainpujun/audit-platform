/**
 * 表格通用组合式函数
 * 封装表格选择、排序、导出等通用逻辑
 */
import { ref, computed } from 'vue'

/**
 * 表格 composable
 * @param {Object} options - 配置选项
 * @returns {Object} 表格状态和方法
 */
export function useTable(options = {}) {
  const {
    rowKey = 'id',
    multiple = true
  } = options

  const selectedRows = ref([])
  const sortProp = ref('')
  const sortOrder = ref('')

  /** 是否有选中行 */
  const hasSelection = computed(() => selectedRows.value.length > 0)

  /** 选中行数量 */
  const selectionCount = computed(() => selectedRows.value.length)

  /** 选中的ID列表 */
  const selectedIds = computed(() => selectedRows.value.map(row => row[rowKey]))

  /**
   * 选择变化回调
   */
  function handleSelectionChange(selection) {
    selectedRows.value = selection
  }

  /**
   * 清空选择
   */
  function clearSelection() {
    selectedRows.value = []
  }

  /**
   * 排序变化回调
   */
  function handleSortChange({ prop, order }) {
    sortProp.value = prop
    sortOrder.value = order === 'ascending' ? 'asc' : order === 'descending' ? 'desc' : ''
  }

  /**
   * 获取排序参数
   */
  function getSortParams() {
    if (!sortProp.value) return {}
    return {
      sort_by: sortProp.value,
      sort_order: sortOrder.value
    }
  }

  /**
   * 行点击选中/取消
   */
  function handleRowClick(row, column, event) {
    // 如果点击的是操作列，不触发选中
    if (column?.type === 'selection' || column?.label === '操作') return
  }

  return {
    selectedRows,
    sortProp,
    sortOrder,
    hasSelection,
    selectionCount,
    selectedIds,
    handleSelectionChange,
    clearSelection,
    handleSortChange,
    getSortParams,
    handleRowClick
  }
}
