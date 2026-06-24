/**
 * 业务常量定义
 * 统一管理审计平台的枚举值和常量
 */

/** 审计类型 */
export const AUDIT_TYPES = {
  ANNUAL: 'annual',
  SPECIAL: 'special',
  INTERNAL: 'internal',
  TAX: 'tax',
  COMPLIANCE: 'compliance',
  OTHER: 'other'
}

export const AUDIT_TYPE_OPTIONS = [
  { label: '年度审计', value: 'annual' },
  { label: '专项审计', value: 'special' },
  { label: '内部审计', value: 'internal' },
  { label: '税务审计', value: 'tax' },
  { label: '合规审计', value: 'compliance' },
  { label: '其他', value: 'other' }
]

export const AUDIT_TYPE_MAP = Object.fromEntries(
  AUDIT_TYPE_OPTIONS.map(item => [item.value, item.label])
)

/** 项目状态 */
export const PROJECT_STATUS = {
  PLANNING: 'planning',
  IN_PROGRESS: 'in_progress',
  REVIEW: 'review',
  COMPLETED: 'completed',
  ARCHIVED: 'archived'
}

export const PROJECT_STATUS_OPTIONS = [
  { label: '计划中', value: 'planning' },
  { label: '进行中', value: 'in_progress' },
  { label: '复核中', value: 'review' },
  { label: '已完成', value: 'completed' },
  { label: '已归档', value: 'archived' }
]

export const PROJECT_STATUS_MAP = Object.fromEntries(
  PROJECT_STATUS_OPTIONS.map(item => [item.value, item.label])
)

export const PROJECT_STATUS_TAG = {
  planning: 'info',
  in_progress: 'primary',
  review: 'warning',
  completed: 'success',
  archived: 'info'
}

/** 底稿状态 */
export const WORKPAPER_STATUS = {
  DRAFT: 'draft',
  PENDING: 'pending',
  APPROVED: 'approved',
  REJECTED: 'rejected',
  ARCHIVED: 'archived'
}

export const WORKPAPER_STATUS_OPTIONS = [
  { label: '草稿', value: 'draft' },
  { label: '待复核', value: 'pending' },
  { label: '已通过', value: 'approved' },
  { label: '已退回', value: 'rejected' },
  { label: '已归档', value: 'archived' }
]

export const WORKPAPER_STATUS_MAP = Object.fromEntries(
  WORKPAPER_STATUS_OPTIONS.map(item => [item.value, item.label])
)

export const WORKPAPER_STATUS_TAG = {
  draft: 'info',
  pending: 'warning',
  approved: 'success',
  rejected: 'danger',
  archived: 'info'
}

/** 底稿类型 */
export const WORKPAPER_TYPES = [
  { label: '货币资金', value: 'cash' },
  { label: '应收账款', value: 'receivable' },
  { label: '存货', value: 'inventory' },
  { label: '固定资产', value: 'fixed_asset' },
  { label: '收入确认', value: 'revenue' },
  { label: '成本费用', value: 'cost' },
  { label: '关联交易', value: 'related_party' },
  { label: '或有事项', value: 'contingency' },
  { label: '综合类', value: 'general' },
  { label: '其他', value: 'other' }
]

/** 错报类型 */
export const MISSTATEMENT_TYPES = {
  MATERIAL: 'material',
  SIGNIFICANT: 'significant',
  IMMATERIAL: 'immaterial'
}

export const MISSTATEMENT_TYPE_OPTIONS = [
  { label: '重大错报', value: 'material' },
  { label: '重要错报', value: 'significant' },
  { label: '不重要错报', value: 'immaterial' }
]

export const MISSTATEMENT_TYPE_MAP = Object.fromEntries(
  MISSTATEMENT_TYPE_OPTIONS.map(item => [item.value, item.label])
)

export const MISSTATEMENT_TYPE_TAG = {
  material: 'danger',
  significant: 'warning',
  immaterial: 'info'
}

/** 整改状态 */
export const RECTIFICATION_STATUS = {
  OPEN: 'open',
  IN_PROGRESS: 'in_progress',
  RESOLVED: 'resolved',
  CLOSED: 'closed'
}

export const RECTIFICATION_STATUS_OPTIONS = [
  { label: '待整改', value: 'open' },
  { label: '整改中', value: 'in_progress' },
  { label: '已整改', value: 'resolved' },
  { label: '已关闭', value: 'closed' }
]

export const RECTIFICATION_STATUS_MAP = Object.fromEntries(
  RECTIFICATION_STATUS_OPTIONS.map(item => [item.value, item.label])
)

export const RECTIFICATION_STATUS_TAG = {
  open: 'danger',
  in_progress: 'warning',
  resolved: 'success',
  closed: 'info'
}

/** 风险等级 */
export const RISK_LEVELS = {
  HIGH: 'high',
  MEDIUM: 'medium',
  LOW: 'low'
}

export const RISK_LEVEL_OPTIONS = [
  { label: '高风险', value: 'high' },
  { label: '中风险', value: 'medium' },
  { label: '低风险', value: 'low' }
]

export const RISK_LEVEL_MAP = Object.fromEntries(
  RISK_LEVEL_OPTIONS.map(item => [item.value, item.label])
)

export const RISK_LEVEL_TAG = {
  high: 'danger',
  medium: 'warning',
  low: 'success'
}

/** 凭证类型 */
export const VOUCHER_TYPES = [
  { label: '收款凭证', value: 'receipt' },
  { label: '付款凭证', value: 'payment' },
  { label: '转账凭证', value: 'transfer' }
]

/** 附件类型 */
export const ATTACHMENT_TYPES = [
  { label: '银行对账单', value: 'bank_statement' },
  { label: '发票', value: 'invoice' },
  { label: '合同', value: 'contract' },
  { label: '函证', value: 'confirmation' },
  { label: '会议纪要', value: 'minutes' },
  { label: '其他', value: 'other' }
]

/** 抽样方法 */
export const SAMPLING_METHODS = [
  { label: '随机抽样', value: 'random', description: '完全随机选取凭证' },
  { label: '系统抽样', value: 'systematic', description: '按固定间隔等距抽样' },
  { label: '风险导向抽样', value: 'risk_based', description: '基于风险评估重点抽样' }
]

/** AI功能类型 */
export const AI_FEATURE_TYPES = {
  PROJECT_ANALYSIS: 'project_analysis',
  RISK_ANALYSIS: 'risk_analysis',
  VOUCHER_ANALYSIS: 'voucher_analysis',
  WORKPAPER_GENERATE: 'workpaper_generate',
  WORKPAPER_REVIEW: 'workpaper_review',
  MISSTATEMENT_ANALYSIS: 'misstatement_analysis',
  OCR_PARSE: 'ocr_parse',
  ANOMALY_DETECT: 'anomaly_detect'
}

/** 文件大小限制（字节） */
export const FILE_SIZE_LIMITS = {
  AVATAR: 2 * 1024 * 1024,       // 2MB
  DOCUMENT: 50 * 1024 * 1024,    // 50MB
  ATTACHMENT: 100 * 1024 * 1024  // 100MB
}

/** 允许的文件类型 */
export const ALLOWED_FILE_TYPES = {
  DOCUMENT: ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'],
  IMAGE: ['.jpg', '.jpeg', '.png', '.gif', '.bmp'],
  DATA: ['.csv', '.json', '.xml', '.txt']
}

/** 分页默认值 */
export const PAGINATION = {
  PAGE: 1,
  PAGE_SIZE: 20,
  PAGE_SIZES: [10, 20, 50, 100]
}
