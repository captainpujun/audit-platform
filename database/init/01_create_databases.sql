-- ============================================================
-- 智审慧计数据库初始化脚本
-- 版本: 1.0.0
-- 数据库: MySQL 8.0+
-- 架构: 双库隔离 (基础业务库 + AI分析附属库)
-- 注意: 请将下方密码替换为你自己的安全密码，或通过 .env 配置
-- ============================================================

-- 创建基础业务库
CREATE DATABASE IF NOT EXISTS `audit_core` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- 创建AI分析结果附属库
CREATE DATABASE IF NOT EXISTS `audit_ai` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建专用数据库用户
CREATE USER IF NOT EXISTS 'audit_app'@'%' IDENTIFIED BY 'change_me_in_production';
GRANT SELECT, INSERT, UPDATE, DELETE ON `audit_core`.* TO 'audit_app'@'%';
GRANT SELECT, INSERT, UPDATE, DELETE ON `audit_ai`.* TO 'audit_app'@'%';
FLUSH PRIVILEGES;

USE `audit_core`;
