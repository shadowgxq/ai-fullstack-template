# 全栈架构

Web 与可选的微信小程序共用业务后端，各自维护登录会话。AI 服务独立接收和执行任务，一次工作流执行称为一个 Run。当前只有测试客户端调用 AI API，用户登录后还不能从业务页面发起 Run。

## 当前链路

下图按调用方向标出进程与存储。两个数据库可以位于同一个 PostgreSQL 实例中。AI API 和 Worker 通过数据库中的持久命令协作，无需保持 HTTP 连接。

```mermaid
flowchart LR
    Web["Web"] -->|/api 代理| Backend["业务后端"]
    Mini["微信小程序"] -->|独立配置后端地址| Backend
    Backend -->|用户资料| Users[("PostgreSQL 业务库")]
    Backend -->|登录限流、凭证撤销、缓存| Redis[("Redis")]
    Client["smoke 客户端"] -->|服务凭证| API["AI API"]
    API -->|创建 Run、查询进度和结果| Runs[("PostgreSQL AI 库")]
    Worker["单 Worker · LangGraph"] -->|领取命令、保存断点和结果| Runs
```

### 账户与业务数据

| 操作 | 请求经过哪里 | 失败时要保护什么 |
|---|---|---|
| Web 注册和登录 | [登录弹窗](../../frontend/src/features/auth/ui/LoginModal/LoginModal.tsx)调用[认证网关](../../frontend/src/features/auth/model/auth.api.ts)。注册成功后再登录，拿到 token 后用 `me` 读取资料 | [注册重名时停止后续登录，登出失败时保留错误](../../frontend/src/features/auth/model/auth.api.test.ts) |
| 小程序登录 | [登录页](../../miniprogram/src/pages/login/index.tsx)通过[小程序网关](../../miniprogram/src/shared/api/gateway.ts)登录已有账户。凭证保存成功后返回，[设置页](../../miniprogram/src/pages/settings/index.tsx)读取当前用户 | [凭证写入失败不能显示登录成功，旧会话的 401 不能清除新会话](../../miniprogram/tests/api.test.ts) |
| 服务端认证 | [认证路由](../../backend/app/api/v1/auth.py)处理注册、登录和登出。[鉴权依赖](../../backend/app/api/dependencies.py)先验证凭证及撤销状态，再读取用户 | [认证所需的 Redis 读写失败时拒绝操作](../../backend/tests/test_redis_safe.py)，只有可选缓存故障才允许回源 |

两个客户端各自维护界面、导航、依赖和应用状态，没有共享运行时包。客户端不互相导入 UI，不持有服务密钥，不直连数据库或 AI 服务。微信身份交换和业务上传仍需补充[服务端契约](../contracts/README.md#小程序消费者)。

后端负责身份、资源授权和业务数据。service 决定业务事务何时提交或回滚，repository 负责查询和写入。详见[后端分层](../engineering/backend/standards/layer-definition.md)和[认证契约](../contracts/README.md#认证与字段错误)。

### Run 执行与恢复

1. **接收。** [AI API](../../ai-service/src/ai_service/api/app.py)校验服务凭证，从配置取得 `scope`。[RunService](../../ai-service/src/ai_service/application/runs.py)通过 `RunStore` 接口调用[存储实现](../../ai-service/src/ai_service/infrastructure/store.py)。新 Run、待执行命令和首条事件在同一事务中写入，API 返回快照。
2. **执行。** [Worker](../../ai-service/src/ai_service/worker.py)取得数据库会话锁后领取命令，按[注册表](../../ai-service/src/ai_service/bootstrap.py)执行 [`echo.v1`](../../ai-service/src/ai_service/workflows/echo.py)，将输入文本原样返回。Worker 锁、LangGraph Checkpoint 和应用写入共用同一连接，断开后旧 Worker 失去写入能力。
3. **完成。** Worker 在同一事务内保存结果或错误、写入终态事件并删除命令。客户端按[Run 契约](../contracts/README.md#run-与事件)轮询快照和事件。查询不会推进任务，断开连接也不会取消任务。

**如果 Worker 在最后一次 Checkpoint 之后、提交结果之前退出**，原命令仍在库中。重启后，Worker 用原 `run_id` 找到 Checkpoint，核对输入并复用已算出的结果。已有终态不可覆盖。该[恢复机制](../engineering/ai-service/standards/checkpoint-and-effects.md)适用于确定性计算。外部请求是否已送达或扣费，需要[独立的调用记录](ai-service/decisions/0002-ledger-and-checkpoint.md)。

## 部署与隔离

- 各应用独立管理依赖。两个 Python 服务不互相导入源码，使用不同数据库和角色，不跨库读写。[静态检查](../../scripts/check_architecture.py)覆盖导入方向和部分事务边界，资源授权需用行为测试验证。
- [本地 Compose](../../compose.yml) 使用开发凭证与回环端口。后端迁移业务表，AI 迁移进程初始化应用表与 Checkpoint 表。API 和 Worker 在迁移后启动，运行时不建表。公网部署前还要落实逐资源授权、配额、TLS、备份、观测和安全验收。
- [启动与检查](../../README.md#本地启动)可只选 Web 和后端。AI [离线自检](../../ai-service/README.md#安装与离线自检)不访问数据库。`/ready` 用于检查依赖，端到端执行看 [smoke](../../scripts/smoke.py)，并发幂等、失锁和恢复见[真实 PostgreSQL 用例](../../ai-service/tests/test_postgres.py)。

## 接入业务工作流

要让用户发起 Run，需新增页面入口，由业务后端校验用户与资源权限，确定用户能访问的 `scope`，再以服务身份调用 AI API。当前服务使用配置指定的单一 `scope`，不支持生产多租户或多 Worker 并发推进同一数据库。[Manager](../../manager/README.md) 负责开发任务和进度，不参与 Run 执行。

接入付费模型前，还需要授权、预算和外部请求恢复。按[能力状态与启用条件](../engineering/ai-service/architecture/technology-baseline.md#能力状态与启用条件)核对前提，方案与取舍见 [Runtime 扩展设计](ai-service/agent-runtime-architecture.md)和[架构决策](ai-service/decisions/README.md)。

## 业务技术方案

[产品需求](../product/README.md)确定业务实体、页面和验收条件。技术方案说明这些需求如何落在现有服务上，哪些职责或接口需要调整。

- 在本目录按需建立 `<area>/overview.md`，说明现状、目标、跨端职责、主流程和适用的失败、重试与回滚路径。
- 复杂功能再用 `<area>/features/<feature>.md` 展开特有流程、迁移和验收条件。共用边界引用本页，接口语义归[跨端契约](../contracts/README.md)。
- 按[交付流程](../engineering/workflow/delivery.md)确认方案后，Change 引用对应版本，只记录本次差异。
