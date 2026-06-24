<template>
  <div class="inventory-notes">
    <el-card shadow="never" class="notes-card">
      <template #header>
        <div class="card-header">
          <span class="title">库存分析模型 - 补充说明</span>
        </div>
      </template>

      <!-- 模型概述 -->
      <div class="section">
        <h3>一、模型概述</h3>
        <p>本库存分析模型采用 <strong>四层架构</strong>，从汇总到明细、从计算到数据源逐层展开，确保分析结果可追溯、可验证。</p>
        <el-table :data="layerOverview" border size="small" class="info-table">
          <el-table-column prop="layer" label="层级" width="140" />
          <el-table-column prop="sheet" label="对应Sheet" width="140" />
          <el-table-column prop="desc" label="说明" />
        </el-table>
      </div>

      <!-- 核心指标公式 -->
      <div class="section">
        <h3>二、核心指标计算公式</h3>

        <h4>1. 库存余额差异</h4>
        <el-card shadow="never" class="formula-card">
          <code>库存余额差异 = 期末库存(财务口径) - 期末库存(业务口径)</code>
        </el-card>
        <p>差异 ≠ 0 时标记为差异项，需进一步追查原因。</p>

        <h4>2. 效期分段</h4>
        <el-table :data="expiryRules" border size="small" class="info-table">
          <el-table-column prop="segment" label="效期分段" width="140" />
          <el-table-column prop="condition" label="判断条件" width="200" />
          <el-table-column prop="depreciation" label="跌价计提比例" width="140" />
          <el-table-column prop="note" label="说明" />
        </el-table>

        <h4>3. 跌价准备计算</h4>
        <el-card shadow="never" class="formula-card">
          <code>跌价准备 = 库存金额 × 计提比例</code><br/>
          <code>供应商可扣金额 = 供应商可退换货 ? 跌价准备 × 可扣比例 : 0</code><br/>
          <code>净跌价 = 跌价准备 - 供应商可扣金额</code>
        </el-card>

        <h4>4. 周转类型判断</h4>
        <el-table :data="turnoverRules" border size="small" class="info-table">
          <el-table-column prop="type" label="周转类型" width="120">
            <template #default="{ row }">
              <el-tag :type="row.tagType" size="small">{{ row.type }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="condition" label="判断条件" />
          <el-table-column prop="priority" label="优先级" width="80" />
        </el-table>

        <h4>5. 库存周转天数</h4>
        <el-card shadow="never" class="formula-card">
          <code>月均销售成本 = (本月销售成本 + 前1月 + 前2月) / 3</code><br/>
          <code>库存周转天数 = 期末库存 / 月均销售成本 × 30</code><br/>
          <p class="formula-note">* 月均销售成本 = 0 时，周转天数置为 null（不适用）</p>
        </el-card>

        <h4>6. 库存占比</h4>
        <el-card shadow="never" class="formula-card">
          <code>库存占比 = 单品期末库存 / 全部商品期末库存总和 × 100%</code>
        </el-card>
      </div>

      <!-- TOP N 分析 -->
      <div class="section">
        <h3>三、TOP N 分析</h3>
        <el-table :data="topRules" border size="small" class="info-table">
          <el-table-column prop="name" label="TOP类别" width="180" />
          <el-table-column prop="sort" label="排序依据" width="200" />
          <el-table-column prop="desc" label="说明" />
        </el-table>
      </div>

      <!-- 数据源要求 -->
      <div class="section">
        <h3>四、数据源要求</h3>
        <el-collapse>
          <el-collapse-item title="商品基础信息 (必填)" name="1">
            <el-table :data="sourceProducts" border size="small" class="info-table">
              <el-table-column prop="field" label="字段" width="140" />
              <el-table-column prop="required" label="必填" width="60" align="center">
                <template #default="{ row }">
                  <el-tag :type="row.required ? 'danger' : 'info'" size="small">{{ row.required ? '是' : '否' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="type" label="类型" width="100" />
              <el-table-column prop="desc" label="说明" />
            </el-table>
          </el-collapse-item>
          <el-collapse-item title="进销存台账数据 (必填)" name="2">
            <el-table :data="sourceLedger" border size="small" class="info-table">
              <el-table-column prop="field" label="字段" width="200" />
              <el-table-column prop="required" label="必填" width="60" align="center">
                <template #default="{ row }">
                  <el-tag :type="row.required ? 'danger' : 'info'" size="small">{{ row.required ? '是' : '否' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="type" label="类型" width="100" />
              <el-table-column prop="desc" label="说明" />
            </el-table>
          </el-collapse-item>
          <el-collapse-item title="效期明细数据 (必填)" name="3">
            <el-table :data="sourceExpiry" border size="small" class="info-table">
              <el-table-column prop="field" label="字段" width="180" />
              <el-table-column prop="required" label="必填" width="60" align="center">
                <template #default="{ row }">
                  <el-tag :type="row.required ? 'danger' : 'info'" size="small">{{ row.required ? '是' : '否' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="type" label="类型" width="100" />
              <el-table-column prop="desc" label="说明" />
            </el-table>
          </el-collapse-item>
        </el-collapse>
      </div>

      <!-- 使用流程 -->
      <div class="section">
        <h3>五、使用流程</h3>
        <el-steps :active="5" align-center finish-status="success">
          <el-step title="上传商品信息" description="导入商品基础档案" />
          <el-step title="上传进销存数据" description="导入分析期间的台账数据" />
          <el-step title="上传效期数据" description="导入批次效期明细" />
          <el-step title="执行计算" description="系统自动计算所有指标" />
          <el-step title="查看结果" description="看板/明细表查看分析结果" />
        </el-steps>
      </div>

      <!-- 注意事项 -->
      <div class="section">
        <h3>六、注意事项</h3>
        <el-alert type="warning" :closable="false" show-icon>
          <template #title>关键注意点</template>
          <template #default>
            <ul class="notice-list">
              <li>商品编码是三张表的关联主键，必须保持一致</li>
              <li>进销存和效期数据的「期间」字段格式为 YYYY-MM</li>
              <li>重新执行计算会覆盖该期间的已有分析结果</li>
              <li>供应商可退换货标记可在效期数据页面手动修改</li>
              <li>TOP N 默认取前10，可在计算时自定义数量</li>
              <li>周转天数计算依赖近3个月的销售成本数据，数据不足时结果可能不准确</li>
            </ul>
          </template>
        </el-alert>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const layerOverview = [
  { layer: '汇总看板层', sheet: 'Dashboard', desc: 'KPI总览、品类分布、周转分布、TOP产品排名，一目了然掌握库存全貌' },
  { layer: '明细计算层', sheet: 'Detail', desc: '每个商品的完整计算结果，含差异、效期、跌价、周转等全部指标' },
  { layer: '源数据层', sheet: 'Source Data', desc: '商品基础信息、进销存台账、效期明细三张原始数据表' },
  { layer: '补充说明层', sheet: 'Notes', desc: '模型逻辑、公式定义、字段说明、使用流程等文档信息' },
]

const expiryRules = [
  { segment: '已过期', condition: '失效日期 < 分析基准日', depreciation: '100%' },
  { segment: '0-6个月', condition: '0 ≤ 距过期月数 ≤ 6', depreciation: '50%' },
  { segment: '7-9个月', condition: '7 ≤ 距过期月数 ≤ 9', depreciation: '0%' },
  { segment: '9个月以上', condition: '距过期月数 > 9', depreciation: '0%' },
]

const turnoverRules = [
  { type: '首次采购', condition: '前1月采购额 = 0 且 前2月采购额 = 0 且 分析月采购额 > 0', tagType: 'info', priority: 1 },
  { type: '不动销', condition: '分析月销售额 = 0 且 期初库存 > 0', tagType: 'danger', priority: 2 },
  { type: '慢周转', condition: '周转天数 > 90天', tagType: 'warning', priority: 3 },
  { type: '正常', condition: '以上条件均不满足', tagType: 'success', priority: 4 },
]

const topRules = [
  { name: '近效期TOP（按净跌价）', sort: '净跌价降序', desc: '即将过期且跌价金额最大的商品，关注减值风险' },
  { name: '慢周转TOP（按周转天数）', sort: '周转天数降序', desc: '周转最慢的商品，关注滞销与资金占用' },
]

const sourceProducts = [
  { field: '商品编码', required: true, type: '字符串', desc: '唯一标识，作为关联键' },
  { field: '商品名称', required: true, type: '字符串', desc: '商品全称' },
  { field: '品类', required: false, type: '字符串', desc: '商品分类' },
  { field: '品牌', required: false, type: '字符串', desc: '品牌名称' },
  { field: '规格型号', required: false, type: '字符串', desc: '规格型号描述' },
  { field: '单位', required: false, type: '字符串', desc: '计量单位' },
]

const sourceLedger = [
  { field: '商品编码', required: true, type: '字符串', desc: '与商品基础信息关联' },
  { field: '期初库存_财务口径', required: false, type: '数值', desc: '期初财务账面库存金额' },
  { field: '期初库存_业务口径', required: false, type: '数值', desc: '期初业务系统库存金额' },
  { field: '采购额_分析月', required: true, type: '数值', desc: '当月采购总额' },
  { field: '采购额_前1月', required: false, type: '数值', desc: '上月采购总额' },
  { field: '采购额_前2月', required: false, type: '数值', desc: '上上月采购总额' },
  { field: '销售额_分析月', required: true, type: '数值', desc: '当月销售总额' },
  { field: '销售额_前1月/前2月', required: false, type: '数值', desc: '前1/2月销售总额' },
  { field: '销售成本_分析月', required: true, type: '数值', desc: '当月销售成本（用于周转计算）' },
  { field: '销售成本_前1月/前2月', required: false, type: '数值', desc: '前1/2月销售成本' },
  { field: '期末库存_财务口径', required: true, type: '数值', desc: '期末财务账面库存金额' },
  { field: '期末库存_业务口径', required: true, type: '数值', desc: '期末业务系统库存金额' },
]

const sourceExpiry = [
  { field: '商品编码', required: true, type: '字符串', desc: '与商品基础信息关联' },
  { field: '批次号', required: false, type: '字符串', desc: '库存批次编号' },
  { field: '失效日期', required: true, type: '日期', desc: '批次失效日期，用于效期分段' },
  { field: '数量', required: false, type: '数值', desc: '该批次数量' },
  { field: '金额', required: true, type: '数值', desc: '该批次库存金额' },
  { field: '供应商名称', required: false, type: '字符串', desc: '供应商全称' },
  { field: '供应商可退换货', required: false, type: '布尔', desc: '是/否，影响跌价准备的可扣金额计算' },
]
</script>

<style scoped>
.inventory-notes {
  padding: 0;
}
.notes-card {
  max-width: 1000px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.title {
  font-size: 18px;
  font-weight: 700;
  color: #303133;
}
.section {
  margin-bottom: 32px;
}
.section h3 {
  font-size: 16px;
  color: #303133;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid #409eff;
  display: inline-block;
}
.section h4 {
  font-size: 14px;
  color: #606266;
  margin: 16px 0 10px;
}
.section p {
  font-size: 14px;
  color: #606266;
  line-height: 1.8;
  margin-bottom: 10px;
}
.formula-card {
  background: #f5f7fa;
  padding: 16px;
  margin-bottom: 12px;
}
.formula-card code {
  font-size: 14px;
  color: #303133;
  font-family: 'Consolas', 'Monaco', monospace;
  line-height: 2;
}
.formula-note {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}
.info-table {
  margin-bottom: 12px;
}
.notice-list {
  margin: 0;
  padding-left: 20px;
}
.notice-list li {
  font-size: 13px;
  line-height: 2;
  color: #606266;
}
</style>
