# AI 服务技术基线

API 和 Worker 从同一个 `ai_service` 包启动，在两个进程中运行。服务用 PostgreSQL 保存 Run、命令、事件和 Checkpoint。进程与存储的选择见 [ADR-0001](../../../architecture/ai-service/decisions/0001-processes-and-storage.md)。

## 当前采用的技术

| 领域 | 实现与版本来源 |
|---|---|
| Python 与依赖 | 开发基线 [Python 3.12](../../../../ai-service/.python-version)，uv 管理 [pyproject.toml](../../../../ai-service/pyproject.toml) 和 [uv.lock](../../../../ai-service/uv.lock) |
| 进程入口 | [CLI](../../../../ai-service/src/ai_service/cli.py) 支持 console script 和 module，显式选择 `api`、`worker`、`migrate` 或 [`check`](../../../../ai-service/src/ai_service/diagnostics.py) |
| API | Uvicorn 加载 [FastAPI 工厂](../../../../ai-service/src/ai_service/api/app.py)，Pydantic 定义 [DTO](../../../../ai-service/src/ai_service/api/schemas.py)，pydantic-settings 解析[配置](../../../../ai-service/src/ai_service/config.py) |
| 编排 | [WorkflowRunner](../../../../ai-service/src/ai_service/agent_core/runtime.py) 按[静态注册表](../../../../ai-service/src/ai_service/bootstrap.py)分派，LangGraph `StateGraph` 执行 [echo](../../../../ai-service/src/ai_service/workflows/echo.py) |
| 持久化 | [Store](../../../../ai-service/src/ai_service/infrastructure/store.py) 使用同步 psycopg 和[版本化 SQL](../../../../ai-service/src/ai_service/infrastructure/migrate.py)。[Worker](../../../../ai-service/src/ai_service/worker.py) 注入 `PostgresSaver` |
| 本地环境 | [Compose](../../../../compose.yml) 配置 PostgreSQL 16，两个进程共用 [AI 镜像](../../../../ai-service/Dockerfile)。AI 命令队列不依赖 Redis |
| 检查 | [Makefile](../../../../ai-service/Makefile) 提供 Ruff、pytest 和离线自检。[CI](../../../../.github/workflows/verify.yml) 另验安装包。当前未配置 mypy、pyright 或 `typecheck` |

直接导入的第三方包要声明为直接依赖，升级同步锁文件。异步改造需一起验证驱动、Saver、资源释放、事务和失锁恢复。

## 能力状态与启用条件

| 状态 | 能力 | 接入或修改时 |
|---|---|---|
| 已实现 | `echo.v1`、服务认证、配置指定的 scope、幂等创建、JSON 事件轮询、单 Worker、Checkpoint 恢复、Worker JSON 日志 | 沿用现有入口和[对应测试](../testing/testing-and-evals.md) |
| 目标设计 | Operation Ledger、预算、`unknown`、ModelPort、ToolRegistry、Artifact Store | 外部调用前先落实授权、持久化和恢复验证 |
| 目标设计 | 人工回答、取消、修订、SSE、不可变审核发布 | 先定义契约和状态迁移，再接入存储、API 和消费者 |
| 按需选择 | 供应商 SDK、LangChain 适配、Langfuse、MCP、RAG、Planner、多 Agent、缓存与长期记忆 | 按任务核对[权限、依赖与上下文](../standards/model-and-tools.md) |
| 需另作架构决策 | 多 Worker、分机存储、异步栈、更换队列或引入 ORM | 更新 ADR、兼容方案和故障测试 |

[Runtime 扩展设计](../../../architecture/ai-service/agent-runtime-architecture.md)说明目标能力之间的关系。设计来源可追溯到 company-lens 的[架构第 3–4 节](https://github.com/shadowgxq/company-lens/blob/e41624299139f80db513ed2dfe4a8fe0112fa233/docs/architecture/ai-architecture.md)和[工程规范第 4–7 节](https://github.com/shadowgxq/company-lens/blob/e41624299139f80db513ed2dfe4a8fe0112fa233/docs/engineering/ai-development-standard.md)。本仓库独立维护依赖和同连接保护。
