-- ============================================================
-- AI分析附属库 audit_ai 表结构
-- 与基础业务库隔离，存储AI分析相关数据
-- ============================================================

USE `audit_ai`;

-- AI分析任务表
CREATE TABLE `ai_analysis_task` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '任务ID',
    `task_no` VARCHAR(50) NOT NULL COMMENT '任务编号',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '关联项目ID(业务库)',
    `task_type` VARCHAR(50) NOT NULL COMMENT '任务类型: ocr_parse|risk_detect|smart_sample|workpaper_gen|compliance_check|anomaly_detect|letter_risk|ai_review',
    `task_name` VARCHAR(200) NOT NULL COMMENT '任务名称',
    `input_params` JSON COMMENT '输入参数JSON',
    `output_result` JSON COMMENT '输出结果JSON',
    `model_id` BIGINT UNSIGNED COMMENT '使用的模型ID',
    `model_name` VARCHAR(100) COMMENT '模型名称',
    `prompt_template` TEXT COMMENT '使用的提示词模板',
    `token_usage` INT COMMENT 'Token消耗量',
    `cost_amount` DECIMAL(10,4) COMMENT '调用成本(元)',
    `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态: 0-待处理 1-处理中 2-已完成 3-失败 4-超时',
    `error_message` TEXT COMMENT '错误信息',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration_ms` INT COMMENT '耗时(毫秒)',
    `operator_id` BIGINT UNSIGNED COMMENT '操作人ID',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_task_no` (`task_no`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_type` (`task_type`),
    INDEX `idx_status` (`status`),
    INDEX `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI分析任务表';

-- AI模型配置表
CREATE TABLE `ai_model_config` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '模型ID',
    `model_name` VARCHAR(100) NOT NULL COMMENT '模型名称',
    `model_code` VARCHAR(50) NOT NULL COMMENT '模型编码',
    `provider` VARCHAR(50) NOT NULL COMMENT '提供商: openai|claude|local|custom',
    `model_type` VARCHAR(50) NOT NULL COMMENT '模型类型: chat|embedding|vision|ocr',
    `api_endpoint` VARCHAR(500) COMMENT 'API端点',
    `api_version` VARCHAR(20) COMMENT 'API版本',
    `max_tokens` INT COMMENT '最大Token数',
    `temperature` DECIMAL(3,2) DEFAULT 0.7 COMMENT '温度参数',
    `cost_per_1k_tokens` DECIMAL(10,6) COMMENT '每千Token成本',
    `is_default` TINYINT NOT NULL DEFAULT 0 COMMENT '是否默认模型: 1-是 0-否',
    `priority` INT NOT NULL DEFAULT 0 COMMENT '优先级(数值越大优先级越高)',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `config_json` JSON COMMENT '扩展配置JSON',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_model_code` (`model_code`),
    INDEX `idx_provider` (`provider`),
    INDEX `idx_type` (`model_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI模型配置表';

-- AI密钥管理表
CREATE TABLE `ai_api_key` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '密钥ID',
    `key_name` VARCHAR(100) NOT NULL COMMENT '密钥名称',
    `provider` VARCHAR(50) NOT NULL COMMENT '提供商',
    `api_key_encrypted` VARCHAR(500) NOT NULL COMMENT '加密后的API Key',
    `api_key_mask` VARCHAR(50) NOT NULL COMMENT '脱敏后的Key(显示用)',
    `rate_limit` INT COMMENT '每分钟请求限制',
    `daily_limit` INT COMMENT '每日请求限制',
    `monthly_budget` DECIMAL(10,2) COMMENT '月度预算(元)',
    `current_month_usage` DECIMAL(10,2) DEFAULT 0 COMMENT '本月已用(元)',
    `expires_at` DATETIME COMMENT '过期时间',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用 1-过期',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_provider` (`provider`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI密钥管理表';

-- AI对话上下文表
CREATE TABLE `ai_conversation` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '对话ID',
    `conversation_no` VARCHAR(50) NOT NULL COMMENT '对话编号',
    `project_id` BIGINT UNSIGNED COMMENT '关联项目ID',
    `user_id` BIGINT UNSIGNED NOT NULL COMMENT '用户ID',
    `conversation_type` VARCHAR(50) NOT NULL COMMENT '对话类型: risk_analysis|document_review|compliance_check|general',
    `title` VARCHAR(200) COMMENT '对话标题',
    `context_window` INT DEFAULT 10 COMMENT '上下文窗口大小',
    `total_messages` INT DEFAULT 0 COMMENT '总消息数',
    `total_tokens` INT DEFAULT 0 COMMENT '总Token消耗',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-进行中 2-已结束 3-已归档',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_conversation_no` (`conversation_no`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI对话上下文表';

-- AI对话消息表
CREATE TABLE `ai_message` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '消息ID',
    `conversation_id` BIGINT UNSIGNED NOT NULL COMMENT '对话ID',
    `role` VARCHAR(20) NOT NULL COMMENT '角色: system|user|assistant',
    `content` TEXT NOT NULL COMMENT '消息内容',
    `token_count` INT COMMENT 'Token数量',
    `model_used` VARCHAR(100) COMMENT '使用的模型',
    `metadata` JSON COMMENT '元数据JSON',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_conversation` (`conversation_id`),
    INDEX `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI对话消息表';

-- AI分析结果详情表
CREATE TABLE `ai_analysis_result` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '结果ID',
    `task_id` BIGINT UNSIGNED NOT NULL COMMENT '任务ID',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `business_type` VARCHAR(50) NOT NULL COMMENT '业务类型: voucher|workpaper|risk|misstatement|contract|bank',
    `business_id` BIGINT UNSIGNED NOT NULL COMMENT '业务记录ID',
    `analysis_type` VARCHAR(50) NOT NULL COMMENT '分析类型: risk_level|anomaly|compliance|summary|suggestion',
    `result_content` TEXT COMMENT '分析结果内容',
    `risk_score` DECIMAL(5,2) COMMENT '风险评分: 0-100',
    `confidence` DECIMAL(5,4) COMMENT '置信度: 0-1',
    `key_findings` JSON COMMENT '关键发现JSON',
    `suggestions` JSON COMMENT '建议JSON',
    `model_name` VARCHAR(100) COMMENT '模型名称',
    `prompt_used` TEXT COMMENT '使用的提示词',
    `raw_response` TEXT COMMENT '原始响应',
    `is_accepted` TINYINT COMMENT '是否被采纳: 1-是 0-否',
    `reviewer_id` BIGINT UNSIGNED COMMENT '审核人ID',
    `review_time` DATETIME COMMENT '审核时间',
    `review_comment` TEXT COMMENT '审核意见',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_task` (`task_id`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_business` (`business_type`, `business_id`),
    INDEX `idx_analysis_type` (`analysis_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI分析结果详情表';

-- AI提示词模板表
CREATE TABLE `ai_prompt_template` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '模板ID',
    `template_code` VARCHAR(50) NOT NULL COMMENT '模板编码',
    `template_name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `template_type` VARCHAR(50) NOT NULL COMMENT '模板类型: risk|ocr|compliance|summary|review',
    `business_scene` VARCHAR(100) COMMENT '业务场景',
    `system_prompt` TEXT COMMENT '系统提示词',
    `user_prompt_template` TEXT NOT NULL COMMENT '用户提示词模板(支持变量替换)',
    `variables` JSON COMMENT '变量列表JSON',
    `model_requirements` JSON COMMENT '模型要求JSON',
    `example_input` TEXT COMMENT '示例输入',
    `example_output` TEXT COMMENT '示例输出',
    `version` VARCHAR(20) NOT NULL DEFAULT '1.0',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态: 1-正常 0-停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_template_code` (`template_code`),
    INDEX `idx_type` (`template_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI提示词模板表';

-- AI调用日志表(用于审计追踪)
CREATE TABLE `ai_call_log` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志ID',
    `call_id` VARCHAR(50) NOT NULL COMMENT '调用ID(唯一标识)',
    `project_id` BIGINT UNSIGNED COMMENT '项目ID',
    `user_id` BIGINT UNSIGNED COMMENT '用户ID',
    `provider` VARCHAR(50) NOT NULL COMMENT '提供商',
    `model_name` VARCHAR(100) NOT NULL COMMENT '模型名称',
    `request_type` VARCHAR(50) NOT NULL COMMENT '请求类型',
    `request_body` TEXT COMMENT '请求体(脱敏后)',
    `response_body` TEXT COMMENT '响应体',
    `input_tokens` INT COMMENT '输入Token数',
    `output_tokens` INT COMMENT '输出Token数',
    `total_tokens` INT COMMENT '总Token数',
    `cost` DECIMAL(10,6) COMMENT '本次调用成本',
    `latency_ms` INT COMMENT '响应延迟(毫秒)',
    `http_status` INT COMMENT 'HTTP状态码',
    `error_code` VARCHAR(50) COMMENT '错误码',
    `error_message` TEXT COMMENT '错误信息',
    `ip_address` VARCHAR(50) COMMENT '请求IP',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_call_id` (`call_id`),
    INDEX `idx_project` (`project_id`),
    INDEX `idx_user` (`user_id`),
    INDEX `idx_created` (`created_at`),
    INDEX `idx_provider` (`provider`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI调用日志表';

-- AI使用统计表(按日聚合)
CREATE TABLE `ai_usage_stats` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '统计ID',
    `stat_date` DATE NOT NULL COMMENT '统计日期',
    `project_id` BIGINT UNSIGNED COMMENT '项目ID',
    `user_id` BIGINT UNSIGNED COMMENT '用户ID',
    `provider` VARCHAR(50) COMMENT '提供商',
    `model_name` VARCHAR(100) COMMENT '模型名称',
    `task_type` VARCHAR(50) COMMENT '任务类型',
    `call_count` INT NOT NULL DEFAULT 0 COMMENT '调用次数',
    `success_count` INT NOT NULL DEFAULT 0 COMMENT '成功次数',
    `fail_count` INT NOT NULL DEFAULT 0 COMMENT '失败次数',
    `total_tokens` BIGINT NOT NULL DEFAULT 0 COMMENT '总Token消耗',
    `total_cost` DECIMAL(10,4) NOT NULL DEFAULT 0 COMMENT '总成本(元)',
    `avg_latency_ms` INT COMMENT '平均延迟(毫秒)',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_daily_stats` (`stat_date`, `project_id`, `user_id`, `provider`, `model_name`, `task_type`),
    INDEX `idx_date` (`stat_date`),
    INDEX `idx_project` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI使用统计表';
