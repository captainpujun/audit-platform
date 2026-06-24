# 智审慧计 · AI审计作业全流程数字化平台

> 面向大中型会计师事务所的智能审计作业平台，覆盖审计项目全生命周期——从程序编制、底稿生成、风险识别到报告输出，深度融合AI能力，实现审计数字化闭环。

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-3776AB.svg)
![Vue](https://img.shields.io/badge/vue-3.4+-4FC08D.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)

---

## ✨ 功能特性

| 模块 | 功能说明 |
|------|----------|
| **组织管理** | 事务所、部门、人员、角色权限体系 |
| **审计项目** | 项目立项、分配、进度跟踪、归档全流程 |
| **审计底稿** | 底稿编制、审核、签发、版本控制 |
| **审计资料** | 凭证归集、分类检索、关联底稿 |
| **错报整改** | 错报登记、整改跟踪、复核闭环 |
| **AI智能分析** | 多模型网关（OpenAI/Claude/本地模型），风险评估、异常检测 |
| **库存分析** | V1单月静态 + V2多期对比动态分析，供应商/采购员评分 |
| **异常告警** | 规则引擎7种运算符，实时告警+通知推送 |
| **报告生成** | 模板化报告，AI摘要生成，数据库自动填充 |
| **数据导入** | 3步向导（模板→预览→导入），支持凭证/库存/台账 |
| **数据导出** | 6种预定义模板，一键导出Excel |
| **系统设置** | 字典管理、操作日志 |
| **工作台** | 项目概览、进度统计、待办提醒 |

---

## 🏗 技术架构

```
┌─────────────────────────────────────────────┐
│            Electron + Vue 3 桌面端           │
│         (Element Plus + Pinia + ECharts)     │
└────────────────────┬────────────────────────┘
                     │ Axios / REST API
┌────────────────────┴────────────────────────┐
│          FastAPI 后端 (Python 3.10)          │
│    (SQLAlchemy 2.0 async + JWT + bcrypt)     │
├─────────────────┬───────────────────────────┤
│  audit_core     │  audit_ai                 │
│  (业务主库)      │  (AI分析库)               │
│  MySQL 8.0      │  MySQL 8.0               │
└─────────────────┴───────────────────────────┤
│         AI Gateway (多模型适配层)             │
│    OpenAI · Claude · 本地大模型              │
└─────────────────────────────────────────────┘
```

**核心技术栈：**

- **后端**：Python 3.10 + FastAPI + SQLAlchemy 2.0 (async) + MySQL 8.0
- **前端**：Vue 3 + Element Plus + Pinia + ECharts 5.5 + Vite
- **认证**：JWT (HS256 + bcrypt)，依赖注入模式
- **数据库**：双库架构 — `audit_core`（业务主库）+ `audit_ai`（AI分析库）
- **ORM继承链**：`BaseCore → BaseModel → AIExtendModel → SoftDeleteModel`
- **AI网关**：FastAPI中间件，支持多Provider热切换

---

## 🚀 快速开始

### 前置条件

- Python 3.10+
- Node.js 18+ / npm 9+
- MySQL 8.0+
- Redis（可选，用于缓存限流）

### 1. 克隆项目

```bash
git clone https://github.com/your-username/audit-platform.git
cd audit-platform
```

### 2. 配置环境变量

```bash
# 后端配置
cd backend
cp .env.example .env
# 编辑 .env，填入你的数据库密码、JWT密钥等
```

`.env` 中的关键配置项：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DB_CORE_PASSWORD` | 业务主库密码 | change_me_in_production |
| `DB_AI_PASSWORD` | AI分析库密码 | change_me_in_production |
| `JWT_SECRET_KEY` | JWT签名密钥 | change_me_to_a_random_secret_key |

### 3. 初始化数据库

```bash
# 创建数据库和用户（修改密码为你自己的）
mysql -u root -p < database/init/01_create_databases.sql
mysql -u root -p audit_core < database/init/02_audit_core_tables.sql
mysql -u root -p audit_ai < database/init/03_audit_ai_tables.sql

# 插入种子数据
mysql -u root -p audit_core < database/seed/init_data.sql
```

或使用 Python 脚本初始化：

```bash
cd backend
pip install -r requirements.txt
python scripts/init_db.py
```

### 4. 启动后端

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
```

### 6. 访问平台

- 前端：http://localhost:5173
- 后端API文档：http://localhost:8000/docs
- 默认管理员账号：`admin`（密码见 `.env` 中 `ADMIN_DEFAULT_PASSWORD`）

---

## 📂 项目结构

```
audit-platform/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/             # API路由（14个模块）
│   │   ├── models/             # ORM模型（双库架构）
│   │   ├── schemas/            # Pydantic数据验证
│   │   ├── services/           # 业务逻辑层
│   │   ├── crud/               # 数据访问层
│   │   ├── core/               # 安全、响应、异常
│   │   ├── db/                 # 数据库会话
│   │   └── config.py           # 配置管理（pydantic-settings）
│   ├── scripts/                # 初始化/测试脚本
│   ├── alembic/                # 数据库迁移
│   └── requirements.txt
│
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── api/                # 15个API模块
│   │   ├── views/              # 14个页面模块
│   │   ├── stores/             # Pinia状态管理
│   │   ├── router/             # 路由配置
│   │   ├── components/         # 公共组件
│   │   └── main.js
│   └── package.json
│
├── ai_gateway/                 # AI多模型适配网关
│   ├── app/
│   │   ├── api/v1/             # 网关API
│   │   ├── providers/          # OpenAI/Claude/本地
│   │   └── core/               # 配置与安全
│   └── requirements.txt
│
├── database/                   # 数据库脚本
│   ├── init/                   # 建库建表SQL
│   └── seed/                   # 种子数据SQL
│
└── docs/                       # 文档
```

---

## 🧪 测试

### E2E测试（Service层）

```bash
cd backend
python scripts/e2e_test_v2.py
```

### HTTP联调测试

```bash
cd backend
python scripts/http_test_v2.py
```

---

## 🤝 贡献指南

欢迎贡献！请遵循以下流程：

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'Add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 Pull Request

**代码规范：**
- Python：遵循 PEP 8，使用 `black` + `isort` 格式化
- Vue/JS：使用 ESLint + 项目配置规则
- 提交信息：使用英文，简洁描述改动内容

---

## 📄 许可证

本项目基于 [MIT License](LICENSE) 开源。

---

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) — 高性能异步Web框架
- [Vue.js](https://vuejs.org/) — 渐进式前端框架
- [Element Plus](https://element-plus.org/) — Vue 3 UI组件库
- [ECharts](https://echarts.apache.org/) — 数据可视化引擎
- [SQLAlchemy](https://www.sqlalchemy.org/) — Python SQL工具包
- [Pydantic](https://docs.pydantic.dev/) — 数据验证与设置管理

---

> **智审慧计** — AI赋能审计，让专业更高效。
