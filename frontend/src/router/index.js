/**
 * 智审慧计 - 路由配置
 */
import { createRouter, createWebHistory } from 'vue-router'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'

// 路由配置
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/Login.vue'),
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: () => import('@/views/layout/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      // 工作台
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/Dashboard.vue'),
        meta: { title: '工作台', icon: 'Monitor' },
      },
      // 组织与人员权限
      {
        path: 'organization',
        name: 'Organization',
        redirect: '/organization/departments',
        meta: { title: '组织管理', icon: 'OfficeBuilding' },
        children: [
          {
            path: 'departments',
            name: 'Departments',
            component: () => import('@/views/organization/Department.vue'),
            meta: { title: '部门管理' },
          },
          {
            path: 'staff',
            name: 'Staff',
            component: () => import('@/views/organization/Staff.vue'),
            meta: { title: '人员管理' },
          },
          {
            path: 'roles',
            name: 'Roles',
            component: () => import('@/views/organization/Role.vue'),
            meta: { title: '角色管理' },
          },
        ],
      },
      // 审计项目
      {
        path: 'audit-project',
        name: 'AuditProject',
        redirect: '/audit-project/list',
        meta: { title: '审计项目', icon: 'Folder' },
        children: [
          {
            path: 'list',
            name: 'ProjectList',
            component: () => import('@/views/audit-project/ProjectList.vue'),
            meta: { title: '项目列表' },
          },
          {
            path: 'detail/:id',
            name: 'ProjectDetail',
            component: () => import('@/views/audit-project/ProjectDetail.vue'),
            meta: { title: '项目详情', hidden: true },
          },
          {
            path: 'risk-assessment',
            name: 'RiskAssessment',
            component: () => import('@/views/audit-project/RiskAssessment.vue'),
            meta: { title: '风险评估' },
          },
        ],
      },
      // 审计资料
      {
        path: 'audit-material',
        name: 'AuditMaterial',
        redirect: '/audit-material/ledger',
        meta: { title: '审计资料', icon: 'Document' },
        children: [
          {
            path: 'ledger',
            name: 'Ledger',
            component: () => import('@/views/audit-material/Ledger.vue'),
            meta: { title: '账套管理' },
          },
          {
            path: 'voucher',
            name: 'Voucher',
            component: () => import('@/views/audit-material/Voucher.vue'),
            meta: { title: '凭证管理' },
          },
          {
            path: 'attachment',
            name: 'Attachment',
            component: () => import('@/views/audit-material/Attachment.vue'),
            meta: { title: '附件管理' },
          },
        ],
      },
      // 审计底稿
      {
        path: 'audit-workpaper',
        name: 'AuditWorkpaper',
        redirect: '/audit-workpaper/list',
        meta: { title: '审计底稿', icon: 'Notebook' },
        children: [
          {
            path: 'list',
            name: 'WorkpaperList',
            component: () => import('@/views/audit-workpaper/WorkpaperList.vue'),
            meta: { title: '底稿列表' },
          },
          {
            path: 'edit/:id',
            name: 'WorkpaperEdit',
            component: () => import('@/views/audit-workpaper/WorkpaperEdit.vue'),
            meta: { title: '底稿编辑', hidden: true },
          },
          {
            path: 'review',
            name: 'WorkpaperReview',
            component: () => import('@/views/audit-workpaper/Review.vue'),
            meta: { title: '底稿复核' },
          },
        ],
      },
      // 错报整改
      {
        path: 'audit-rectification',
        name: 'AuditRectification',
        redirect: '/audit-rectification/misstatements',
        meta: { title: '错报整改', icon: 'Warning' },
        children: [
          {
            path: 'misstatements',
            name: 'Misstatements',
            component: () => import('@/views/audit-rectification/MisstatementList.vue'),
            meta: { title: '错报台账' },
          },
          {
            path: 'tracking',
            name: 'Tracking',
            component: () => import('@/views/audit-rectification/Tracking.vue'),
            meta: { title: '整改跟踪' },
          },
        ],
      },
      // AI功能
      {
        path: 'ai',
        name: 'AI',
        redirect: '/ai/chat',
        meta: { title: 'AI助手', icon: 'MagicStick' },
        children: [
          {
            path: 'chat',
            name: 'AIChat',
            component: () => import('@/views/ai/AIChat.vue'),
            meta: { title: 'AI对话' },
          },
          {
            path: 'tasks',
            name: 'AITasks',
            component: () => import('@/views/ai/AITasks.vue'),
            meta: { title: 'AI任务' },
          },
          {
            path: 'config',
            name: 'AIConfig',
            component: () => import('@/views/ai/AIConfig.vue'),
            meta: { title: 'AI配置' },
          },
        ],
      },
      // 库存分析
      {
        path: 'inventory-analysis',
        name: 'InventoryAnalysis',
        redirect: '/inventory-analysis/overview',
        meta: { title: '库存分析', icon: 'Goods' },
        children: [
          {
            path: 'overview',
            name: 'InventoryOverview',
            component: () => import('@/views/inventory-analysis/Overview.vue'),
            meta: { title: '整体概览' },
          },
          {
            path: 'company',
            name: 'InventoryCompany',
            component: () => import('@/views/inventory-analysis/Company.vue'),
            meta: { title: '公司整体层' },
          },
          {
            path: 'supplier',
            name: 'InventorySupplier',
            component: () => import('@/views/inventory-analysis/Supplier.vue'),
            meta: { title: '供应商分析' },
          },
          {
            path: 'buyer',
            name: 'InventoryBuyer',
            component: () => import('@/views/inventory-analysis/Buyer.vue'),
            meta: { title: '采购员业绩' },
          },
          {
            path: 'sku',
            name: 'InventorySku',
            component: () => import('@/views/inventory-analysis/SkuAnalysis.vue'),
            meta: { title: '核心SKU分析' },
          },
          {
            path: 'dashboard',
            name: 'InventoryDashboard',
            redirect: '/inventory-analysis/overview',
            meta: { title: '汇总看板(V1)' },
          },
          {
            path: 'detail',
            name: 'InventoryDetail',
            component: () => import('@/views/inventory-analysis/DetailTable.vue'),
            meta: { title: '明细计算' },
          },
          {
            path: 'source',
            name: 'InventorySource',
            component: () => import('@/views/inventory-analysis/SourceData.vue'),
            meta: { title: '源数据管理' },
          },
          {
            path: 'notes',
            name: 'InventoryNotes',
            component: () => import('@/views/inventory-analysis/Notes.vue'),
            meta: { title: '补充说明' },
          },
        ],
      },
      // 报告生成
      {
        path: 'report',
        name: 'Report',
        redirect: '/report/list',
        meta: { title: '报告生成', icon: 'DataAnalysis' },
        children: [
          {
            path: 'list',
            name: 'ReportList',
            component: () => import('@/views/report/ReportList.vue'),
            meta: { title: '报告列表' },
          },
          {
            path: 'generate',
            name: 'ReportGenerate',
            component: () => import('@/views/report/ReportGenerate.vue'),
            meta: { title: '生成报告' },
          },
          {
            path: 'templates',
            name: 'ReportTemplates',
            component: () => import('@/views/report/ReportTemplate.vue'),
            meta: { title: '报告模板' },
          },
        ],
      },
      // 数据工具
      {
        path: 'data-tools',
        name: 'DataTools',
        redirect: '/data-tools/import',
        meta: { title: '数据工具', icon: 'Upload' },
        children: [
          {
            path: 'import',
            name: 'DataImport',
            component: () => import('@/views/data-tools/DataImport.vue'),
            meta: { title: '数据导入' },
          },
        ],
      },
      // 异常告警
      {
        path: 'alert',
        name: 'Alert',
        redirect: '/alert/records',
        meta: { title: '异常告警', icon: 'Bell' },
        children: [
          {
            path: 'rules',
            name: 'AlertRules',
            component: () => import('@/views/alert/AlertRules.vue'),
            meta: { title: '告警规则' },
          },
          {
            path: 'records',
            name: 'AlertRecords',
            component: () => import('@/views/alert/AlertRecords.vue'),
            meta: { title: '告警记录' },
          },
        ],
      },
      // 系统设置
      {
        path: 'system',
        name: 'System',
        redirect: '/system/dict',
        meta: { title: '系统设置', icon: 'Setting' },
        children: [
          {
            path: 'dict',
            name: 'Dict',
            component: () => import('@/views/system/Dict.vue'),
            meta: { title: '数据字典' },
          },
          {
            path: 'log',
            name: 'Log',
            component: () => import('@/views/system/Log.vue'),
            meta: { title: '操作日志' },
          },
        ],
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '404', public: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  NProgress.start()

  // 设置页面标题
  document.title = to.meta.title
    ? `${to.meta.title} - 智审慧计`
    : '智审慧计'

  // 公开页面直接放行
  if (to.meta.public) {
    next()
    return
  }

  // 检查登录状态
  const token = localStorage.getItem('access_token')
  if (!token) {
    next('/login')
    return
  }

  next()
})

router.afterEach(() => {
  NProgress.done()
})

export default router
