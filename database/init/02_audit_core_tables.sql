-- ============================================================
-- 基础业务库 audit_core 表结构
-- 模块: 组织与人员权限、审计项目、审计资料、审计底稿、错报整改
-- 所有业务表预留AI扩展字段
-- ============================================================

USE `audit_core`;

-- ============================================================
-- 1. 组织与人员权限模块
-- ============================================================

-- 事务所基本信息表
CREATE TABLE `firm` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '事务所ID',
    `firm_name` VARCHAR(200) NOT NULL COMMENT '事务所名称',
    `unified_credit_code` VARCHAR(18) COMMENT '统一社会信用代码',
    `legal_representative` VARCHAR(50) COMMENT '法定代表人',
    `contact_phone` VARCHAR(20) COMMENT '联系电话',
    `address` VARCHAR(500) COMMENT '地址',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级: low/medium/high/critical',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度: 0.0000-1.0000',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='事务所基本信息表';

-- 部门表
CREATE TABLE `department` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '部门ID',
    `firm_id` BIGINT UNSIGNED NOT NULL COMMENT '事务所ID',
    `parent_id` BIGINT UNSIGNED COMMENT '上级部门ID',
    `dept_name` VARCHAR(100) NOT NULL COMMENT '部门名称',
    `dept_code` VARCHAR(50) NOT NULL COMMENT '部门编码',
    `dept_type` TINYINT NOT NULL COMMENT '部门类型: 1-合伙人办公室 2-审计部 3-质控部 4-技术支持部 5-行政部',
    `manager_id` BIGINT UNSIGNED COMMENT '部门负责人ID',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_firm_code` (`firm_id`, `dept_code`),
    INDEX `idx_parent` (`parent_id`),
    INDEX `idx_firm` (`firm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='部门表';

-- 人员表(注册会计师/审计人员)
CREATE TABLE `staff` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '人员ID',
    `firm_id` BIGINT UNSIGNED NOT NULL COMMENT '事务所ID',
    `employee_no` VARCHAR(50) NOT NULL COMMENT '工号',
    `name` VARCHAR(50) NOT NULL COMMENT '姓名',
    `gender` TINYINT COMMENT '性别: 1-男 2-女',
    `id_card` VARCHAR(18) COMMENT '身份证号',
    `phone` VARCHAR(20) COMMENT '手机号',
    `email` VARCHAR(100) COMMENT '邮箱',
    `position` VARCHAR(100) COMMENT '职务',
    `title` VARCHAR(100) COMMENT '职称',
    `cpa_no` VARCHAR(50) COMMENT '注册会计师证书编号',
    `cpa_issue_date` DATE COMMENT 'CPA证书颁发日期',
    `cpa_expire_date` DATE COMMENT 'CPA证书有效期',
    `qualification_level` TINYINT NOT NULL DEFAULT 1 COMMENT '资质等级: 1-助理审计员 2-审计员 3-项目经理 4-高级经理 5-合伙人',
    `hire_date` DATE COMMENT '入职日期',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-在职 2-离职 3-休假',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_firm_empno` (`firm_id`, `employee_no`),
    INDEX `idx_cpa_no` (`cpa_no`),
    INDEX `idx_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='人员表';

-- 人员部门关联表
CREATE TABLE `staff_department` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `staff_id` BIGINT UNSIGNED NOT NULL COMMENT '人员ID',
    `department_id` BIGINT UNSIGNED NOT NULL COMMENT '部门ID',
    `is_primary` TINYINT NOT NULL DEFAULT 1 COMMENT '是否主部门: 1-是 0-否',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_staff_dept` (`staff_id`, `department_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='人员部门关联表';

-- 角色表
CREATE TABLE `role` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '角色ID',
    `firm_id` BIGINT UNSIGNED NOT NULL COMMENT '事务所ID',
    `role_name` VARCHAR(50) NOT NULL COMMENT '角色名称',
    `role_code` VARCHAR(50) NOT NULL COMMENT '角色编码',
    `role_type` TINYINT NOT NULL COMMENT '角色类型: 1-系统角色 2-自定义角色',
    `description` VARCHAR(500) COMMENT '角色描述',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_firm_code` (`firm_id`, `role_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色表';

-- 权限表
CREATE TABLE `permission` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '权限ID',
    `parent_id` BIGINT UNSIGNED COMMENT '上级权限ID',
    `perm_name` VARCHAR(100) NOT NULL COMMENT '权限名称',
    `perm_code` VARCHAR(100) NOT NULL COMMENT '权限编码',
    `perm_type` TINYINT NOT NULL COMMENT '权限类型: 1-菜单 2-按钮 3-数据 4-API',
    `resource_url` VARCHAR(500) COMMENT '资源URL',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '排序',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_perm_code` (`perm_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='权限表';

-- 角色权限关联表
CREATE TABLE `role_permission` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `role_id` BIGINT UNSIGNED NOT NULL COMMENT '角色ID',
    `permission_id` BIGINT UNSIGNED NOT NULL COMMENT '权限ID',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_role_perm` (`role_id`, `permission_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色权限关联表';

-- 用户角色关联表
CREATE TABLE `staff_role` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `staff_id` BIGINT UNSIGNED NOT NULL COMMENT '人员ID',
    `role_id` BIGINT UNSIGNED NOT NULL COMMENT '角色ID',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_staff_role` (`staff_id`, `role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户角色关联表';


-- ============================================================
-- 2. 审计项目全生命周期模块
-- ============================================================

-- 被审计单位(客户)表
CREATE TABLE `client` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '客户ID',
    `firm_id` BIGINT UNSIGNED NOT NULL COMMENT '事务所ID',
    `client_name` VARCHAR(200) NOT NULL COMMENT '客户名称',
    `unified_credit_code` VARCHAR(18) COMMENT '统一社会信用代码',
    `industry` VARCHAR(100) COMMENT '所属行业',
    `enterprise_scale` TINYINT COMMENT '企业规模: 1-大型 2-中型 3-小型 4-微型',
    `legal_representative` VARCHAR(50) COMMENT '法定代表人',
    `contact_person` VARCHAR(50) COMMENT '联系人',
    `contact_phone` VARCHAR(20) COMMENT '联系电话',
    `address` VARCHAR(500) COMMENT '注册地址',
    `risk_rating` TINYINT COMMENT '风险评级: 1-低 2-中 3-高',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_firm` (`firm_id`),
    INDEX `idx_name` (`client_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='被审计单位表';

-- 审计项目表
CREATE TABLE `audit_project` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '项目ID',
    `firm_id` BIGINT UNSIGNED NOT NULL COMMENT '事务所ID',
    `project_code` VARCHAR(50) NOT NULL COMMENT '项目编号',
    `project_name` VARCHAR(200) NOT NULL COMMENT '项目名称',
    `project_type` TINYINT NOT NULL COMMENT '项目类型: 1-年度审计 2-专项审计 3-验资 4-清算审计 5-其他',
    `client_id` BIGINT UNSIGNED NOT NULL COMMENT '被审计单位ID',
    `audit_period_start` DATE COMMENT '审计期间开始',
    `audit_period_end` DATE COMMENT '审计期间结束',
    `planned_start_date` DATE COMMENT '计划开始日期',
    `planned_end_date` DATE COMMENT '计划结束日期',
    `actual_start_date` DATE COMMENT '实际开始日期',
    `actual_end_date` DATE COMMENT '实际结束日期',
    `project_status` TINYINT NOT NULL DEFAULT 1 COMMENT '项目状态: 1-立项 2-业务约定 3-风险评估 4-现场外勤 5-报告出具 6-归档 7-终止',
    `partner_id` BIGINT UNSIGNED COMMENT '项目合伙人ID',
    `manager_id` BIGINT UNSIGNED COMMENT '项目经理ID',
    `engagement_letter_no` VARCHAR(50) COMMENT '业务约定书编号',
    `total_budget_hours` DECIMAL(10,2) COMMENT '预算总工时',
    `actual_hours` DECIMAL(10,2) COMMENT '实际工时',
    `audit_fee` DECIMAL(15,2) COMMENT '审计费用',
    `remarks` TEXT COMMENT '备注',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-终止',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `created_by` BIGINT UNSIGNED COMMENT '创建人ID',
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_firm_code` (`firm_id`, `project_code`),
    INDEX `idx_client` (`client_id`),
    INDEX `idx_status` (`project_status`),
    INDEX `idx_partner` (`partner_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审计项目表';

-- 项目组成员表
CREATE TABLE `project_member` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `staff_id` BIGINT UNSIGNED NOT NULL COMMENT '人员ID',
    `project_role` TINYINT NOT NULL COMMENT '项目角色: 1-合伙人 2-项目经理 3-高级审计员 4-审计员 5-助理',
    `join_date` DATE COMMENT '加入日期',
    `leave_date` DATE COMMENT '离开日期',
    `is_active` TINYINT NOT NULL DEFAULT 1 COMMENT '是否在组: 1-是 0-否',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_project_staff` (`project_id`, `staff_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='项目组成员表';

-- 风险评估表
CREATE TABLE `risk_assessment` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '风险评估ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `assessment_type` TINYINT NOT NULL COMMENT '评估类型: 1-总体策略 2-具体计划',
    `inherent_risk` TINYINT COMMENT '固有风险: 1-低 2-中 3-高',
    `control_risk` TINYINT COMMENT '控制风险: 1-低 2-中 3-高',
    `detection_risk` TINYINT COMMENT '检查风险: 1-低 2-中 3-高',
    `overall_risk` TINYINT COMMENT '总体风险: 1-低 2-中 3-高',
    `materiality_amount` DECIMAL(15,2) COMMENT '重要性水平金额',
    `assessment_content` TEXT COMMENT '评估内容',
    `assessment_conclusion` TEXT COMMENT '评估结论',
    `assessor_id` BIGINT UNSIGNED COMMENT '评估人ID',
    `reviewer_id` BIGINT UNSIGNED COMMENT '复核人ID',
    `assessment_date` DATE COMMENT '评估日期',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-草稿 2-已提交 3-已复核',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_project` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='风险评估表';

-- 项目进度跟踪表
CREATE TABLE `project_progress` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `stage` TINYINT NOT NULL COMMENT '阶段: 1-立项 2-业务约定 3-风险评估 4-现场外勤 5-报告出具 6-归档',
    `stage_status` TINYINT NOT NULL DEFAULT 1 COMMENT '阶段状态: 1-未开始 2-进行中 3-已完成',
    `start_date` DATE COMMENT '开始日期',
    `end_date` DATE COMMENT '结束日期',
    `operator_id` BIGINT UNSIGNED COMMENT '操作人ID',
    `remarks` TEXT COMMENT '备注',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_project_stage` (`project_id`, `stage`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='项目进度跟踪表';


-- ============================================================
-- 3. 审计资料归集模块
-- ============================================================

-- 企业账套表
CREATE TABLE `account_set` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '账套ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `client_id` BIGINT UNSIGNED NOT NULL COMMENT '客户ID',
    `set_name` VARCHAR(100) NOT NULL COMMENT '账套名称',
    `fiscal_year` YEAR NOT NULL COMMENT '会计年度',
    `accounting_standard` TINYINT NOT NULL COMMENT '会计准则: 1-企业会计准则 2-小企业会计准则 3-政府会计准则',
    `currency` VARCHAR(10) NOT NULL DEFAULT 'CNY' COMMENT '记账本位币',
    `software` VARCHAR(100) COMMENT '财务软件',
    `import_time` DATETIME COMMENT '导入时间',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-作废',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_client` (`client_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='企业账套表';

-- 记账凭证表
CREATE TABLE `voucher` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '凭证ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `account_set_id` BIGINT UNSIGNED NOT NULL COMMENT '账套ID',
    `voucher_no` VARCHAR(50) NOT NULL COMMENT '凭证号',
    `voucher_date` DATE NOT NULL COMMENT '凭证日期',
    `period` VARCHAR(7) NOT NULL COMMENT '会计期间: YYYY-MM',
    `voucher_type` VARCHAR(20) COMMENT '凭证类型: 记/收/付/转',
    `total_debit` DECIMAL(15,2) NOT NULL DEFAULT 0 COMMENT '借方合计',
    `total_credit` DECIMAL(15,2) NOT NULL DEFAULT 0 COMMENT '贷方合计',
    `attachment_count` INT DEFAULT 0 COMMENT '附件张数',
    `summary` VARCHAR(500) COMMENT '摘要',
    `prepared_by` VARCHAR(50) COMMENT '制单人',
    `reviewed_by` VARCHAR(50) COMMENT '审核人',
    `is_audited` TINYINT NOT NULL DEFAULT 0 COMMENT '是否已审: 1-是 0-否',
    `audit_sampled` TINYINT NOT NULL DEFAULT 0 COMMENT '是否抽中: 1-是 0-否',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-作废',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_set_voucher` (`account_set_id`, `voucher_no`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_date` (`voucher_date`),
    INDEX `idx_period` (`period`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='记账凭证表';

-- 凭证明细表
CREATE TABLE `voucher_detail` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '明细ID',
    `voucher_id` BIGINT UNSIGNED NOT NULL COMMENT '凭证ID',
    `line_no` INT NOT NULL COMMENT '行号',
    `account_code` VARCHAR(20) NOT NULL COMMENT '科目编码',
    `account_name` VARCHAR(100) NOT NULL COMMENT '科目名称',
    `summary` VARCHAR(500) COMMENT '摘要',
    `debit_amount` DECIMAL(15,2) NOT NULL DEFAULT 0 COMMENT '借方金额',
    `credit_amount` DECIMAL(15,2) NOT NULL DEFAULT 0 COMMENT '贷方金额',
    `auxiliary_code` VARCHAR(100) COMMENT '辅助核算编码',
    `auxiliary_name` VARCHAR(200) COMMENT '辅助核算名称',
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    PRIMARY KEY (`id`),
    INDEX `idx_voucher` (`voucher_id`),
    INDEX `idx_account` (`account_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='凭证明细表';

-- 合同表
CREATE TABLE `contract` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '合同ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `contract_no` VARCHAR(50) COMMENT '合同编号',
    `contract_name` VARCHAR(200) NOT NULL COMMENT '合同名称',
    `contract_type` TINYINT COMMENT '合同类型: 1-销售 2-采购 3-租赁 4-借款 5-其他',
    `party_a` VARCHAR(200) COMMENT '甲方',
    `party_b` VARCHAR(200) COMMENT '乙方',
    `contract_amount` DECIMAL(15,2) COMMENT '合同金额',
    `sign_date` DATE COMMENT '签订日期',
    `start_date` DATE COMMENT '开始日期',
    `end_date` DATE COMMENT '结束日期',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-作废',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_project` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='合同表';

-- 银行流水表
CREATE TABLE `bank_transaction` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '流水ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `bank_name` VARCHAR(100) NOT NULL COMMENT '银行名称',
    `account_no` VARCHAR(50) NOT NULL COMMENT '银行账号',
    `account_name` VARCHAR(100) COMMENT '账户名称',
    `transaction_date` DATE NOT NULL COMMENT '交易日期',
    `transaction_no` VARCHAR(100) COMMENT '交易流水号',
    `transaction_type` VARCHAR(20) COMMENT '交易类型: 收/付',
    `amount` DECIMAL(15,2) NOT NULL COMMENT '交易金额',
    `balance` DECIMAL(15,2) COMMENT '余额',
    `counterparty` VARCHAR(200) COMMENT '对方户名',
    `counterparty_account` VARCHAR(50) COMMENT '对方账号',
    `summary` VARCHAR(500) COMMENT '摘要',
    `is_matched` TINYINT NOT NULL DEFAULT 0 COMMENT '是否已核对: 1-是 0-否',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_date` (`transaction_date`),
    INDEX `idx_account` (`account_no`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='银行流水表';

-- 审计资料附件表
CREATE TABLE `audit_attachment` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '附件ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `category` TINYINT NOT NULL COMMENT '资料类别: 1-营业执照 2-章程 3-会议纪要 4-银行对账单 5-纳税申报表 6-其他',
    `file_name` VARCHAR(200) NOT NULL COMMENT '文件名称',
    `file_path` VARCHAR(500) NOT NULL COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小(字节)',
    `file_type` VARCHAR(20) COMMENT '文件类型',
    `upload_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
    `uploader_id` BIGINT UNSIGNED COMMENT '上传人ID',
    `description` VARCHAR(500) COMMENT '描述',
    `ocr_status` TINYINT NOT NULL DEFAULT 0 COMMENT 'OCR状态: 0-未处理 1-处理中 2-已完成 3-失败',
    `ocr_result` TEXT COMMENT 'OCR识别结果JSON',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-删除',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审计资料附件表';


-- ============================================================
-- 4. 审计底稿管控模块
-- ============================================================

-- 底稿模板表
CREATE TABLE `workpaper_template` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '模板ID',
    `firm_id` BIGINT UNSIGNED NOT NULL COMMENT '事务所ID',
    `template_name` VARCHAR(200) NOT NULL COMMENT '模板名称',
    `template_code` VARCHAR(50) NOT NULL COMMENT '模板编码',
    `template_type` TINYINT NOT NULL COMMENT '模板类型: 1-综合类 2-资产类 3-负债类 4-权益类 5-损益类 6-其他',
    `template_content` TEXT COMMENT '模板内容JSON',
    `version` VARCHAR(20) NOT NULL DEFAULT '1.0' COMMENT '版本号',
    `is_standard` TINYINT NOT NULL DEFAULT 1 COMMENT '是否标准模板: 1-是 0-否',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `created_by` BIGINT UNSIGNED COMMENT '创建人ID',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_firm_code` (`firm_id`, `template_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='底稿模板表';

-- 审计工作底稿表
CREATE TABLE `workpaper` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '底稿ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `template_id` BIGINT UNSIGNED COMMENT '模板ID',
    `workpaper_code` VARCHAR(50) NOT NULL COMMENT '底稿编号',
    `workpaper_name` VARCHAR(200) NOT NULL COMMENT '底稿名称',
    `workpaper_type` TINYINT NOT NULL COMMENT '底稿类型: 1-综合类 2-资产类 3-负债类 4-权益类 5-损益类 6-其他',
    `audit_subject` VARCHAR(100) COMMENT '审计科目',
    `content` LONGTEXT COMMENT '底稿内容',
    `conclusion` TEXT COMMENT '审计结论',
    `version` INT NOT NULL DEFAULT 1 COMMENT '版本号',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-草稿 2-编制完成 3-一级复核 4-二级复核 5-三级复核 6-归档',
    `editor_id` BIGINT UNSIGNED COMMENT '编制人ID',
    `edit_time` DATETIME COMMENT '编制时间',
    `reviewer_l1_id` BIGINT UNSIGNED COMMENT '一级复核人(项目负责人)ID',
    `review_l1_time` DATETIME COMMENT '一级复核时间',
    `review_l1_opinion` TEXT COMMENT '一级复核意见',
    `reviewer_l2_id` BIGINT UNSIGNED COMMENT '二级复核人(部门经理)ID',
    `review_l2_time` DATETIME COMMENT '二级复核时间',
    `review_l2_opinion` TEXT COMMENT '二级复核意见',
    `reviewer_l3_id` BIGINT UNSIGNED COMMENT '三级复核人(质控)ID',
    `review_l3_time` DATETIME COMMENT '三级复核时间',
    `review_l3_opinion` TEXT COMMENT '三级复核意见',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_project_code` (`project_id`, `workpaper_code`),
    INDEX `idx_template` (`template_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审计工作底稿表';

-- 底稿版本历史表
CREATE TABLE `workpaper_version` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '版本ID',
    `workpaper_id` BIGINT UNSIGNED NOT NULL COMMENT '底稿ID',
    `version_no` INT NOT NULL COMMENT '版本号',
    `content` LONGTEXT COMMENT '底稿内容',
    `change_summary` VARCHAR(500) COMMENT '变更说明',
    `editor_id` BIGINT UNSIGNED COMMENT '编辑人ID',
    `edit_time` DATETIME NOT NULL COMMENT '编辑时间',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_workpaper` (`workpaper_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='底稿版本历史表';

-- 底稿复核记录表
CREATE TABLE `workpaper_review` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '复核ID',
    `workpaper_id` BIGINT UNSIGNED NOT NULL COMMENT '底稿ID',
    `review_level` TINYINT NOT NULL COMMENT '复核级别: 1-一级 2-二级 3-三级',
    `reviewer_id` BIGINT UNSIGNED NOT NULL COMMENT '复核人ID',
    `review_result` TINYINT COMMENT '复核结果: 1-通过 2-退回修改 3-有条件通过',
    `review_opinion` TEXT COMMENT '复核意见',
    `review_time` DATETIME NOT NULL COMMENT '复核时间',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_workpaper` (`workpaper_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='底稿复核记录表';


-- ============================================================
-- 5. 审计错报整改台账模块
-- ============================================================

-- 审计错报表
CREATE TABLE `audit_misstatement` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '错报ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `misstatement_no` VARCHAR(50) NOT NULL COMMENT '错报编号',
    `misstatement_type` TINYINT NOT NULL COMMENT '错报类型: 1-事实错报 2-判断错报 3-推断错报',
    `misstatement_category` VARCHAR(100) COMMENT '错报分类',
    `affected_account` VARCHAR(100) COMMENT '影响科目',
    `misstatement_amount` DECIMAL(15,2) COMMENT '错报金额',
    `misstatement_desc` TEXT NOT NULL COMMENT '错报描述',
    `cause_analysis` TEXT COMMENT '原因分析',
    `risk_level` TINYINT NOT NULL COMMENT '风险等级: 1-低 2-中 3-高 4-重大',
    `is_material` TINYINT NOT NULL DEFAULT 0 COMMENT '是否重大错报: 1-是 0-否',
    `suggested_adjustment` TEXT COMMENT '建议调整分录',
    `client_response` TEXT COMMENT '被审计单位回应',
    `is_adjusted` TINYINT NOT NULL DEFAULT 0 COMMENT '是否已调整: 1-是 0-否',
    `adjusted_amount` DECIMAL(15,2) COMMENT '已调整金额',
    `residual_amount` DECIMAL(15,2) COMMENT '未调整余额',
    `discovered_by` BIGINT UNSIGNED COMMENT '发现人ID',
    `discovered_date` DATE COMMENT '发现日期',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-待处理 2-整改中 3-已整改 4-已关闭',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_project_no` (`project_id`, `misstatement_no`),
    INDEX `idx_risk` (`risk_level`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审计错报表';

-- 整改跟踪表
CREATE TABLE `rectification_tracking` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '整改ID',
    `misstatement_id` BIGINT UNSIGNED NOT NULL COMMENT '错报ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `rectification_action` TEXT NOT NULL COMMENT '整改措施',
    `responsible_person` VARCHAR(50) COMMENT '责任人',
    `responsible_dept` VARCHAR(100) COMMENT '责任部门',
    `deadline` DATE COMMENT '整改期限',
    `actual_completion_date` DATE COMMENT '实际完成日期',
    `rectification_status` TINYINT NOT NULL DEFAULT 1 COMMENT '整改状态: 1-待整改 2-整改中 3-已完成 4-逾期',
    `rectification_evidence` TEXT COMMENT '整改证据',
    `follow_up_date` DATE COMMENT '回访日期',
    `follow_up_result` TEXT COMMENT '回访结果',
    `follow_up_by` BIGINT UNSIGNED COMMENT '回访人ID',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_misstatement` (`misstatement_id`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_status` (`rectification_status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='整改跟踪表';

-- 管理建议书表
CREATE TABLE `management_letter` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '建议书ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `letter_no` VARCHAR(50) NOT NULL COMMENT '建议书编号',
    `letter_type` TINYINT NOT NULL COMMENT '类型: 1-管理建议书 2-致治理层函',
    `title` VARCHAR(200) NOT NULL COMMENT '标题',
    `content` LONGTEXT COMMENT '内容',
    `issue_date` DATE COMMENT '签发日期',
    `issuer_id` BIGINT UNSIGNED COMMENT '签发人ID',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-草稿 2-已签发 3-已送达',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    -- AI扩展字段
    `ai_result` TEXT COMMENT 'AI分析结果JSON',
    `ai_risk_level` VARCHAR(20) COMMENT 'AI风险等级',
    `ai_confidence` DECIMAL(5,4) COMMENT 'AI置信度',
    `ai_analysis_log` TEXT COMMENT 'AI分析日志JSON',
    PRIMARY KEY (`id`),
    INDEX `idx_project` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='管理建议书表';


-- ============================================================
-- 6. 系统公共表
-- ============================================================

-- 操作日志表
CREATE TABLE `operation_log` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志ID',
    `user_id` BIGINT UNSIGNED COMMENT '操作人ID',
    `module` VARCHAR(50) NOT NULL COMMENT '模块',
    `action` VARCHAR(50) NOT NULL COMMENT '操作',
    `target_type` VARCHAR(50) COMMENT '目标类型',
    `target_id` BIGINT UNSIGNED COMMENT '目标ID',
    `request_data` TEXT COMMENT '请求数据',
    `response_data` TEXT COMMENT '响应数据',
    `ip_address` VARCHAR(50) COMMENT 'IP地址',
    `user_agent` VARCHAR(500) COMMENT 'UserAgent',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_user` (`user_id`),
    INDEX `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- 文件存储表
CREATE TABLE `file_storage` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '文件ID',
    `file_name` VARCHAR(200) NOT NULL COMMENT '文件名',
    `file_path` VARCHAR(500) NOT NULL COMMENT '文件路径',
    `file_size` BIGINT NOT NULL COMMENT '文件大小(字节)',
    `file_type` VARCHAR(50) COMMENT '文件类型',
    `file_hash` VARCHAR(64) COMMENT '文件MD5哈希',
    `storage_type` TINYINT NOT NULL DEFAULT 1 COMMENT '存储类型: 1-本地 2-OSS 3-S3',
    `bucket` VARCHAR(100) COMMENT '存储桶',
    `uploader_id` BIGINT UNSIGNED COMMENT '上传人ID',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_hash` (`file_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文件存储表';

-- 数据字典表
CREATE TABLE `dict_type` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '字典ID',
    `dict_type` VARCHAR(100) NOT NULL COMMENT '字典类型',
    `dict_name` VARCHAR(100) NOT NULL COMMENT '字典名称',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `remark` VARCHAR(500) COMMENT '备注',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_dict_type` (`dict_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='数据字典类型表';

CREATE TABLE `dict_data` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '数据ID',
    `dict_type` VARCHAR(100) NOT NULL COMMENT '字典类型',
    `dict_label` VARCHAR(100) NOT NULL COMMENT '字典标签',
    `dict_value` VARCHAR(100) NOT NULL COMMENT '字典值',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '排序',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `remark` VARCHAR(500) COMMENT '备注',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_dict_type` (`dict_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='数据字典数据表';
