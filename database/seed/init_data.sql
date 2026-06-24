-- ============================================================
-- 初始化种子数据
-- ============================================================

USE `audit_core`;

-- 初始化事务所
INSERT INTO `firm` (`firm_name`, `unified_credit_code`, `legal_representative`, `contact_phone`, `status`) VALUES
('示例会计师事务所', '91320000MA1XXXXX', '张三', '025-88888888', 1);

-- 初始化部门
INSERT INTO `department` (`firm_id`, `parent_id`, `dept_name`, `dept_code`, `dept_type`, `status`) VALUES
(1, NULL, '合伙人办公室', 'PARTNER', 1, 1),
(1, NULL, '审计一部', 'AUDIT_01', 2, 1),
(1, NULL, '审计二部', 'AUDIT_02', 2, 1),
(1, NULL, '质控部', 'QC', 3, 1),
(1, NULL, '技术支持部', 'TECH', 4, 1),
(1, NULL, '行政部', 'ADMIN', 5, 1);

-- 初始化角色
INSERT INTO `role` (`firm_id`, `role_name`, `role_code`, `role_type`, `description`, `status`) VALUES
(1, '系统管理员', 'SYS_ADMIN', 1, '系统最高权限', 1),
(1, '合伙人', 'PARTNER', 1, '项目合伙人', 1),
(1, '项目经理', 'PM', 1, '项目经理', 1),
(1, '高级审计员', 'SENIOR', 1, '高级审计员', 1),
(1, '审计员', 'AUDITOR', 1, '审计员', 1),
(1, '助理审计员', 'ASSISTANT', 1, '助理审计员', 1),
(1, '质控复核员', 'QC_REVIEWER', 1, '质控部复核人员', 1);

-- 初始化权限
INSERT INTO `permission` (`parent_id`, `perm_name`, `perm_code`, `perm_type`, `resource_url`, `sort_order`, `status`) VALUES
-- 系统管理
(NULL, '系统管理', 'system', 1, '/system', 1, 1),
(1, '组织管理', 'system:org', 1, '/system/org', 1, 1),
(2, '部门管理', 'system:org:dept', 1, '/system/org/dept', 1, 1),
(2, '人员管理', 'system:org:staff', 1, '/system/org/staff', 2, 1),
(2, '角色管理', 'system:org:role', 1, '/system/org/role', 3, 1),
(1, '字典管理', 'system:dict', 1, '/system/dict', 2, 1),
-- 审计项目
(NULL, '审计项目', 'project', 1, '/project', 2, 1),
(7, '项目列表', 'project:list', 1, '/project/list', 1, 1),
(7, '项目创建', 'project:create', 2, NULL, 2, 1),
(7, '项目编辑', 'project:edit', 2, NULL, 3, 1),
(7, '风险评估', 'project:risk', 1, '/project/risk', 4, 1),
-- 审计资料
(NULL, '审计资料', 'material', 1, '/material', 3, 1),
(12, '账套管理', 'material:ledger', 1, '/material/ledger', 1, 1),
(12, '凭证管理', 'material:voucher', 1, '/material/voucher', 2, 1),
(12, '附件管理', 'material:attachment', 1, '/material/attachment', 3, 1),
-- 审计底稿
(NULL, '审计底稿', 'workpaper', 1, '/workpaper', 4, 1),
(16, '底稿编制', 'workpaper:edit', 1, '/workpaper/edit', 1, 1),
(16, '底稿复核', 'workpaper:review', 1, '/workpaper/review', 2, 1),
(16, '底稿归档', 'workpaper:archive', 2, NULL, 3, 1),
-- 错报整改
(NULL, '错报整改', 'rectification', 1, '/rectification', 5, 1),
(20, '错报录入', 'rectification:create', 2, NULL, 1, 1),
(20, '整改跟踪', 'rectification:track', 1, '/rectification/track', 2, 1),
-- AI功能
(NULL, 'AI功能', 'ai', 1, '/ai', 6, 1),
(23, 'AI分析', 'ai:analysis', 2, NULL, 1, 1),
(23, 'AI配置', 'ai:config', 1, '/ai/config', 2, 1),
(23, 'AI日志', 'ai:log', 1, '/ai/log', 3, 1);

-- 初始化数据字典
INSERT INTO `dict_type` (`dict_type`, `dict_name`, `status`) VALUES
('project_type', '项目类型', 1),
('project_status', '项目状态', 1),
('risk_level', '风险等级', 1),
('workpaper_type', '底稿类型', 1),
('workpaper_status', '底稿状态', 1),
('misstatement_type', '错报类型', 1),
('qualification_level', '资质等级', 1),
('enterprise_scale', '企业规模', 1),
('accounting_standard', '会计准则', 1);

INSERT INTO `dict_data` (`dict_type`, `dict_label`, `dict_value`, `sort_order`, `status`) VALUES
-- 项目类型
('project_type', '年度审计', '1', 1, 1),
('project_type', '专项审计', '2', 2, 1),
('project_type', '验资', '3', 3, 1),
('project_type', '清算审计', '4', 4, 1),
('project_type', '其他', '5', 5, 1),
-- 项目状态
('project_status', '立项', '1', 1, 1),
('project_status', '业务约定', '2', 2, 1),
('project_status', '风险评估', '3', 3, 1),
('project_status', '现场外勤', '4', 4, 1),
('project_status', '报告出具', '5', 5, 1),
('project_status', '归档', '6', 6, 1),
('project_status', '终止', '7', 7, 1),
-- 风险等级
('risk_level', '低', '1', 1, 1),
('risk_level', '中', '2', 2, 1),
('risk_level', '高', '3', 3, 1),
('risk_level', '重大', '4', 4, 1),
-- 底稿类型
('workpaper_type', '综合类', '1', 1, 1),
('workpaper_type', '资产类', '2', 2, 1),
('workpaper_type', '负债类', '3', 3, 1),
('workpaper_type', '权益类', '4', 4, 1),
('workpaper_type', '损益类', '5', 5, 1),
('workpaper_type', '其他', '6', 6, 1),
-- 底稿状态
('workpaper_status', '草稿', '1', 1, 1),
('workpaper_status', '编制完成', '2', 2, 1),
('workpaper_status', '一级复核', '3', 3, 1),
('workpaper_status', '二级复核', '4', 4, 1),
('workpaper_status', '三级复核', '5', 5, 1),
('workpaper_status', '归档', '6', 6, 1),
-- 错报类型
('misstatement_type', '事实错报', '1', 1, 1),
('misstatement_type', '判断错报', '2', 2, 1),
('misstatement_type', '推断错报', '3', 3, 1),
-- 资质等级
('qualification_level', '助理审计员', '1', 1, 1),
('qualification_level', '审计员', '2', 2, 1),
('qualification_level', '项目经理', '3', 3, 1),
('qualification_level', '高级经理', '4', 4, 1),
('qualification_level', '合伙人', '5', 5, 1),
-- 企业规模
('enterprise_scale', '大型', '1', 1, 1),
('enterprise_scale', '中型', '2', 2, 1),
('enterprise_scale', '小型', '3', 3, 1),
('enterprise_scale', '微型', '4', 4, 1),
-- 会计准则
('accounting_standard', '企业会计准则', '1', 1, 1),
('accounting_standard', '小企业会计准则', '2', 2, 1),
('accounting_standard', '政府会计准则', '3', 3, 1);


-- ============================================================
-- AI附属库初始化数据
-- ============================================================

USE `audit_ai`;

-- 初始化AI模型配置
INSERT INTO `ai_model_config` (`model_name`, `model_code`, `provider`, `model_type`, `api_endpoint`, `max_tokens`, `temperature`, `is_default`, `priority`, `status`) VALUES
('GPT-4o', 'gpt-4o', 'openai', 'chat', 'https://api.openai.com/v1/chat/completions', 128000, 0.7, 1, 100, 1),
('GPT-4o-mini', 'gpt-4o-mini', 'openai', 'chat', 'https://api.openai.com/v1/chat/completions', 128000, 0.7, 0, 80, 1),
('Claude 3.5 Sonnet', 'claude-3-5-sonnet', 'claude', 'chat', 'https://api.anthropic.com/v1/messages', 200000, 0.7, 0, 90, 1),
('Claude 3 Haiku', 'claude-3-haiku', 'claude', 'chat', 'https://api.anthropic.com/v1/messages', 200000, 0.7, 0, 70, 1),
('本地私有化模型', 'local-default', 'local', 'chat', 'http://localhost:11434/api/chat', 32000, 0.7, 0, 50, 1);

-- 初始化AI提示词模板
INSERT INTO `ai_prompt_template` (`template_code`, `template_name`, `template_type`, `business_scene`, `system_prompt`, `user_prompt_template`, `variables`, `status`) VALUES
('RISK_ASSESS', '风险评估分析', 'risk', 'risk_assessment', '你是一位资深审计风险评估专家，精通中国注册会计师审计准则和国际审计准则。请基于提供的审计项目信息进行风险评估分析。', '请对以下审计项目进行风险评估分析：\n\n项目名称：{{project_name}}\n被审计单位：{{client_name}}\n行业：{{industry}}\n审计期间：{{audit_period}}\n\n请从以下维度分析：\n1. 固有风险评估\n2. 控制风险评估\n3. 重大错报风险\n4. 审计重点领域\n5. 建议的审计策略', '["project_name", "client_name", "industry", "audit_period"]', 1),
('VOUCHER_ANALYZE', '凭证分析', 'risk', 'voucher_analysis', '你是一位精通财务审计的专家，擅长分析记账凭证的真实性和合规性。', '请分析以下记账凭证：\n\n凭证号：{{voucher_no}}\n日期：{{voucher_date}}\n摘要：{{summary}}\n借方合计：{{total_debit}}\n贷方合计：{{total_credit}}\n\n请分析：\n1. 凭证是否存在异常\n2. 借贷是否平衡\n3. 是否存在重大错报风险\n4. 建议的审计程序', '["voucher_no", "voucher_date", "summary", "total_debit", "total_credit"]', 1),
('WORKPAPER_REVIEW', '底稿AI复核', 'review', 'workpaper_review', '你是一位质控复核专家，负责复核审计工作底稿的完整性和合规性。', '请复核以下审计工作底稿：\n\n底稿名称：{{workpaper_name}}\n审计科目：{{audit_subject}}\n底稿类型：{{workpaper_type}}\n\n底稿内容：\n{{content}}\n\n请检查：\n1. 底稿是否完整\n2. 审计程序是否充分\n3. 审计证据是否适当\n4. 审计结论是否合理\n5. 是否符合审计准则要求', '["workpaper_name", "audit_subject", "workpaper_type", "content"]', 1),
('OCR_PARSE', 'OCR文档解析', 'ocr', 'document_parse', '你是一位文档解析专家，负责从扫描文档中提取结构化财务数据。', '请解析以下OCR识别结果，提取关键财务信息：\n\n原始文本：\n{{ocr_text}}\n\n请提取：\n1. 文档类型（发票/银行回单/合同等）\n2. 关键字段和数值\n3. 日期信息\n4. 金额信息\n5. 关联方信息', '["ocr_text"]', 1),
('COMPLIANCE_CHECK', '合规性检查', 'compliance', 'audit_compliance', '你是一位审计准则合规性检查专家，熟悉中国注册会计师审计准则(CSA)和国际审计准则(ISA)。', '请检查以下审计工作是否符合审计准则：\n\n审计事项：{{audit_item}}\n执行的程序：{{procedure}}\n获取的证据：{{evidence}}\n形成的结论：{{conclusion}}\n\n请评估：\n1. 是否符合相关审计准则要求\n2. 审计程序是否充分\n3. 审计证据是否适当\n4. 需要改进的地方', '["audit_item", "procedure", "evidence", "conclusion"]', 1);
