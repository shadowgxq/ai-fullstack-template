# AI 服务分层与文件组织

源码位于 [ai_service](../../../../ai-service/src/ai_service)。新增模块时先确定它需要哪些内部依赖，再选择目录。

## 模块职责

| 模块 | 负责 | 允许导入的内部模块 |
|---|---|---|
| `agent_core/` | `contracts.py` 中的类型和错误、`ports.py` 中的 Protocol、`runtime.py` 中的注册分派 | 本层 |
| `application/` | `RunService` 处理命令与查询，按 `RunStore` 协议调用原子操作 | 本层、`agent_core` |
| `api/` | 路由、认证依赖、公开 DTO、错误映射 | 本层、`application`、`agent_core`。仅 `api/app.py` 可另导入配置和基础设施 |
| `workflows/` | 图装配、Node、路由和工作流输入输出映射 | 本层、`agent_core` |
| `infrastructure/` | PostgreSQL Store、迁移、Worker 日志及外部适配器 | 本层、`agent_core`、`config` |

[架构检查](../../../../scripts/check_architecture.py)覆盖静态导入和相对导入。`application` 与 `agent_core` 也不能导入 FastAPI、psycopg 或 LangGraph。新增层时同步检查规则和回归用例。动态调用、授权和副作用另行复核。

## 依赖与装配

- [`create_app`](../../../../ai-service/src/ai_service/api/app.py) 读取配置，将具体 Store 和受信 scope 注入 `RunService`。Run 的创建和查询都经过该服务。Store 封装[短事务](checkpoint-and-effects.md)，不套用后端 Repository 的提交规则。
- `/health` 只报告进程存活。`/ready` 直接调用 `Store.ready()` 检查所需表是否可读，不执行迁移，也不经过 Run 业务流程。两种探针的区别见[就绪测试](../../../../ai-service/tests/test_unit.py)。
- [Worker](../../../../ai-service/src/ai_service/worker.py) 持锁并创建 Saver，把绑定该 Saver 的执行函数交给 [`bootstrap.create_runner`](../../../../ai-service/src/ai_service/bootstrap.py)。Runner 只按已注册的 ID 分派调用，图内调度留给 LangGraph。
- 只注册服务端认可的 callable，禁止按用户输入动态导入。新增公开 workflow 时一起更新 [输入 schema](../../../../ai-service/src/ai_service/api/schemas.py)、注册表和[离线自检](../../../../ai-service/src/ai_service/diagnostics.py)。
- `cli.py` 选择进程，`config.py` 校验环境配置。导入时不连接数据库、执行迁移或启动服务。

## 文件落点

简单工作流沿用 [`workflows/echo.py`](../../../../ai-service/src/ai_service/workflows/echo.py) 的单文件结构。职责增加后，按需拆到 `workflows/<name>/` 下的 `graph.py`、`state.py`、`nodes.py` 和 `schemas.py`。只有确实使用版本化资源时才创建 `resources/<name>/`，其中不放密钥、可执行脚本或未经审核的远端配置。

应用迁移放在 [infrastructure/migrations/](../../../../ai-service/src/ai_service/infrastructure/migrations/)，测试沿用 [tests/test_*.py](../../../../ai-service/tests/) 的平铺结构。
