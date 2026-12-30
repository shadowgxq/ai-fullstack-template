# Agent Runtime 扩展设计

当前 [AI 服务](../README.md#run-执行与恢复)只执行确定性的 `echo.v1`。接入模型或工具后，Worker 可能在供应商已计费、响应尚未保存时退出。引入人工审核后，工作流结束和用户能读取结果也可能发生在不同时间。

下文是这两类问题的扩展方案。现有能力与接入条件见 [AI 技术基线](../../engineering/ai-service/architecture/technology-baseline.md#能力状态与启用条件)，设计取舍见 [ADR](decisions/README.md)。

## 产品与运行时的职责

- **产品**定义业务输入与输出、工作流、提示词、允许使用的工具、完成条件和评估样本。行业实体、业务公式和页面交互留在产品侧。
- **Runtime** 管理 Run 生命周期、幂等、恢复、预算、授权、事件和产物。业务工作流可以细化阶段与质量标准，不能自行放宽权限或改变恢复规则。
- **API 与 Worker** 沿用[当前分工](../README.md#run-执行与恢复)。两者从同一版本的 Python 包启动，首期保留 PostgreSQL 命令队列和单 Worker，扩容条件见 [ADR-0001](decisions/0001-processes-and-storage.md)。

`api → application → agent_core` 是核心依赖方向。工作流组合 core 接口，基础设施层适配具体实现。工作流、工具和策略先显式注册，出现多个业务的稳定共性后再考虑插件或独立包。模块位置见[分层与文件组织](../../engineering/ai-service/standards/layer-and-file-organization.md)。

## 执行、评估与发布

| 阶段 | 需要保存的事实 | 约束 |
|---|---|---|
| 接收 | `RunManifest` 固定 scope、规范化输入、workflow/schema/policy 版本、能力和预算 | 同一 scope 下，幂等键绑定同一请求。Run 与命令一起提交 |
| 执行 | `TaskAttempt` 记录任务、依赖、本次尝试的编号、状态和输入输出引用 | 同一 Run 同时只允许一个执行者推进。重启时按原 Checkpoint 恢复 |
| 调用 | `Operation` 记录稳定身份、payload hash、外部请求状态和 `response_ref` | 区分同一操作的重试和输入变化后的新操作 |
| 通知 | `RunEvent` 保存 Run 内递增的 sequence、公开事件类型和安全摘要 | 事件随状态提交，公开快照标出已覆盖的事件序号 |
| 评估 | `CompletionResult` 记录执行结论、结果质量、未决问题和可用的结果引用 | Completion Gate 按业务标准检查输出和证据 |
| 发布 | `Artifact` 记录类型、schema 版本、内容 hash、scope、输入引用和存储位置 | Release Gate 核对审核对象、权限、取消意图和输入版本，再提交唯一正式引用 |

设计中，Completion Gate 可以给出 `completed`、`partial`、`blocked` 或 `failed`。`completed` 只说明执行正常结束。内容可靠但不完整时才考虑 `partial`。当前[公开快照](../../contracts/README.md#run-与事件)没有 `partial` 和 `blocked` 状态。

发布前还要做一次独立判断。例如，审核通过后正文又被修改，原审核不再覆盖新版正文。即使工作流已经完成，Release Gate 也必须阻止这次发布。审核与修订规则见 [ADR-0004](decisions/0004-immutable-delivery.md)。

## 外部请求中断后如何恢复

Checkpoint 记录工作流执行到哪一步。应用库保存 Run、命令、事件、人工回答、调用记录、预算和产物元数据。Artifact Store 保存大型原始响应与不可变正文。本地写入和供应商请求无法放在同一事务中，调用顺序决定了崩溃后有哪些证据可用。

1. 冻结操作身份与请求内容，确认对应 Checkpoint 已持久化。
2. 在 Operation Ledger 中登记本次尝试并预留预算，提交后才向供应商发出请求。
3. 先保存完整响应与已知用量，再把 `response_ref` 交还工作流。

| 恢复时能确认什么 | 下一步 |
|---|---|
| 找到与操作和输入匹配的响应 | 复用响应，不再发送请求 |
| 能证明请求没有发出 | 在权限、预算和重试次数允许时重试 |
| 请求可能已发出，找不到响应 | 将操作记为 `unknown`，保留预算预留，先向供应商核对或交由人工处理 |

`unknown` 是单次调用的状态。创建 Run 的幂等键无法保证供应商只执行或计费一次。取舍见 [ADR-0002](decisions/0002-ledger-and-checkpoint.md)，实现细节见 [Checkpoint 与副作用](../../engineering/ai-service/standards/checkpoint-and-effects.md)。

## 模型与工具的权限

`ContextAssembler` 按任务选择上下文，保留来源和裁剪记录。`ModelPort` 统一处理结构化输入输出、原始响应和用量。`ToolRegistry` 只提供显式注册且授权的工具。`BudgetPolicy` 在调用前预留请求次数、token、时间和可核实的费用。

外部输入输出都要校验 schema。未知值保留 `null` 和原因。网页、文件、历史记忆、工具结果及模型输出均按不可信数据处理，不能据此扩大 scope、注册工具、修改预算或绕过完成检查。

Planner、MCP、RAG、模型路由、缓存、长期记忆和多 Agent 按需接入，沿用同一套授权、版本、调用记录、预算、产物与评估规则。细节见[模型与工具](../../engineering/ai-service/standards/model-and-tools.md)。

## 接口如何扩展

现有字段与错误见[提供方 OpenAPI](../../contracts/generated/ai-service.openapi.json) 和 [Run 契约](../../contracts/README.md#run-与事件)。以下路径均以 `/api/v1` 为前缀。公开 DTO 不暴露 ORM 对象、Graph State、供应商原始响应或内部推理。

| 已有接口 | 扩展时要解决的问题 |
|---|---|
| `POST /runs` | 执行配置也要纳入幂等判断，创建时冻结版本和预算 |
| `GET /runs/{run_id}` | 快照继续用 `last_sequence` 标明已覆盖的进度，便于断线重连 |
| `GET /runs/{run_id}/events` | 在 JSON 轮询基础上增加 SSE 续读，只推送已持久化的事件 |
| `GET /runs/{run_id}/result` | 引入审核后，只允许读取正式发布的结果 |

| 拟新增接口 | 目标语义 |
|---|---|
| `POST /runs/{run_id}/answers` | 幂等接收当前等待节点的人工回答，拒绝过期回答 |
| `POST /runs/{run_id}/continue` | 从可恢复的故障继续 |
| `POST /runs/{run_id}/cancel` | 幂等登记取消意图，与发布按事务顺序裁定 |
| `POST /runs/{run_id}/revisions` | 从原 Run 创建关联修订，保留已发布版本 |
| `GET /artifacts/{artifact_id}` | 校验 scope、类型与发布资格后读取产物 |

断线、重复投递和游标过期的处理见 [ADR-0003](decisions/0003-api-events-contract.md)。具体实现遵循 [API、事件与产物规范](../../engineering/ai-service/standards/api-events-and-artifacts.md)。

## 启用与验收

本地默认运行确定性流程，引入录制样本后可离线回放。真实模型、搜索和外部工具须明确授权，由可信配置限制供应商、凭证、额度和网络范围。默认不开放 shell、任意代码执行或浏览器控制。对外服务还需认证、逐资源授权、并发限制、日志脱敏、产物访问控制及备份恢复演练。

| 故障场景 | 验收时检查什么 |
|---|---|
| 同一 scope 内同键并发创建、命令重复投递 | 相同请求只创建一个 Run，不同请求明确冲突。同一命令只推进一次，预算只预留一次 |
| 首个 Checkpoint 前、响应保存后、发布前后退出 | 没有 Checkpoint 时可从冻结输入开始。已保存的响应可复用，已发布的结果不会被覆盖 |
| 请求可能已送达，响应未保存 | 调用保留为 `unknown`，预算不释放，自动重发次数为零 |
| 重复回答、过期回答、取消后收到迟到响应 | 回答只消费一次，不恢复错误节点。取消先被接受时，迟到响应只入调用记录 |
| schema、权限、预算、工具参数或版本不满足要求 | 阻断相应操作。注入指令不能扩大权限、泄露秘密或写入未授权记忆 |
| 观测服务不可用 | 降级可见，已提交状态、调用记录和结果仍可核对 |

确定性测试检查协议与恢复，录制回放检查解析和回归，真实调用记录模型、数据时间、费用与波动。证据要求见[测试与 Evals](../../engineering/ai-service/testing/testing-and-evals.md#三类证据不能互相替代)。
