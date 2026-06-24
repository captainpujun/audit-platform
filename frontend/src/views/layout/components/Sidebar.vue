<template>
  <div class="sidebar-container">
    <!-- Logo -->
    <div class="logo">
      <el-icon :size="24"><Notebook /></el-icon>
      <span v-show="!isCollapse" class="logo-text">智审慧计</span>
    </div>

    <!-- 菜单 -->
    <el-scrollbar>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        router
        :collapse-transition="false"
      >
        <!-- 工作台 -->
        <el-menu-item index="/dashboard">
          <el-icon><Monitor /></el-icon>
          <span>工作台</span>
        </el-menu-item>

        <!-- 组织管理 -->
        <el-sub-menu index="/organization">
          <template #title>
            <el-icon><OfficeBuilding /></el-icon>
            <span>组织管理</span>
          </template>
          <el-menu-item index="/organization/departments">部门管理</el-menu-item>
          <el-menu-item index="/organization/staff">人员管理</el-menu-item>
          <el-menu-item index="/organization/roles">角色管理</el-menu-item>
        </el-sub-menu>

        <!-- 审计项目 -->
        <el-sub-menu index="/audit-project">
          <template #title>
            <el-icon><Folder /></el-icon>
            <span>审计项目</span>
          </template>
          <el-menu-item index="/audit-project/list">项目列表</el-menu-item>
          <el-menu-item index="/audit-project/risk-assessment">风险评估</el-menu-item>
        </el-sub-menu>

        <!-- 审计资料 -->
        <el-sub-menu index="/audit-material">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>审计资料</span>
          </template>
          <el-menu-item index="/audit-material/ledger">账套管理</el-menu-item>
          <el-menu-item index="/audit-material/voucher">凭证管理</el-menu-item>
          <el-menu-item index="/audit-material/attachment">附件管理</el-menu-item>
        </el-sub-menu>

        <!-- 审计底稿 -->
        <el-sub-menu index="/audit-workpaper">
          <template #title>
            <el-icon><Notebook /></el-icon>
            <span>审计底稿</span>
          </template>
          <el-menu-item index="/audit-workpaper/list">底稿列表</el-menu-item>
          <el-menu-item index="/audit-workpaper/review">底稿复核</el-menu-item>
        </el-sub-menu>

        <!-- 错报整改 -->
        <el-sub-menu index="/audit-rectification">
          <template #title>
            <el-icon><Warning /></el-icon>
            <span>错报整改</span>
          </template>
          <el-menu-item index="/audit-rectification/misstatements">错报台账</el-menu-item>
          <el-menu-item index="/audit-rectification/tracking">整改跟踪</el-menu-item>
        </el-sub-menu>

        <!-- 库存分析 -->
        <el-sub-menu index="/inventory-analysis">
          <template #title>
            <el-icon><Goods /></el-icon>
            <span>库存分析</span>
          </template>
          <el-menu-item index="/inventory-analysis/overview">整体概览</el-menu-item>
          <el-menu-item index="/inventory-analysis/company">公司整体层</el-menu-item>
          <el-menu-item index="/inventory-analysis/supplier">供应商分析</el-menu-item>
          <el-menu-item index="/inventory-analysis/buyer">采购员业绩</el-menu-item>
          <el-menu-item index="/inventory-analysis/sku">核心SKU分析</el-menu-item>
          <el-menu-item index="/inventory-analysis/detail">明细计算</el-menu-item>
          <el-menu-item index="/inventory-analysis/source">源数据管理</el-menu-item>
          <el-menu-item index="/inventory-analysis/notes">补充说明</el-menu-item>
        </el-sub-menu>

        <!-- 报告生成 -->
        <el-sub-menu index="/report">
          <template #title>
            <el-icon><DataAnalysis /></el-icon>
            <span>报告生成</span>
          </template>
          <el-menu-item index="/report/list">报告列表</el-menu-item>
          <el-menu-item index="/report/generate">生成报告</el-menu-item>
          <el-menu-item index="/report/templates">报告模板</el-menu-item>
        </el-sub-menu>

        <!-- 数据工具 -->
        <el-sub-menu index="/data-tools">
          <template #title>
            <el-icon><Upload /></el-icon>
            <span>数据工具</span>
          </template>
          <el-menu-item index="/data-tools/import">数据导入</el-menu-item>
        </el-sub-menu>

        <!-- 异常告警 -->
        <el-sub-menu index="/alert">
          <template #title>
            <el-icon><Bell /></el-icon>
            <span>异常告警</span>
          </template>
          <el-menu-item index="/alert/records">告警记录</el-menu-item>
          <el-menu-item index="/alert/rules">告警规则</el-menu-item>
        </el-sub-menu>

        <!-- AI助手 -->
        <el-sub-menu index="/ai">
          <template #title>
            <el-icon><MagicStick /></el-icon>
            <span>AI助手</span>
          </template>
          <el-menu-item index="/ai/chat">AI对话</el-menu-item>
          <el-menu-item index="/ai/tasks">AI任务</el-menu-item>
          <el-menu-item index="/ai/config">AI配置</el-menu-item>
        </el-sub-menu>

        <!-- 系统设置 -->
        <el-sub-menu index="/system">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统设置</span>
          </template>
          <el-menu-item index="/system/dict">数据字典</el-menu-item>
          <el-menu-item index="/system/log">操作日志</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-scrollbar>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const props = defineProps({
  isCollapse: {
    type: Boolean,
    default: false,
  },
})

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.sidebar-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-text {
  white-space: nowrap;
}

:deep(.el-menu) {
  border-right: none;
}

:deep(.el-sub-menu .el-menu-item) {
  min-width: auto;
}
</style>
