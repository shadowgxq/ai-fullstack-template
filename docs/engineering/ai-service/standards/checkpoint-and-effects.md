# Checkpoint、事务与副作用

## 当前必须保持的不变量

[Worker](../../../../ai-service/src/ai_service/worker.py) 通过 PostgreSQL 会话锁保证同一数据库只有一个执行者。锁、`PostgresSaver(connection)` 和应用写入共用同一条 psycopg 连接。连接丢失后旧执行者必须停止，禁止另开 Saver 连接续写。释放锁前要等当前图完成写入。

Checkpoint 与应用状态各自提交。[Store](../../../../ai-service/src/ai_service/infrastructure/store.py) 用短事务保护以下操作，事务内不执行整张图、外部请求或人工等待。

| 操作 | 同一事务内完成 | 重复或中断时 |
|---|---|---|
| `create` | 写入 Run、命令和 `queued` 事件 | 同一 scope 下，同键同请求返回原 Run，内容不同则冲突 |
| `claim_next` | 首次领取时改为 `running`，递增序号并写事件 | 重启可再次领取仍有命令的 `running` 任务，不重复写开始事件 |
| `finish` | 仅从 `running` 写入结果或错误、终态事件并删除命令 | 已结束的 Run 不可覆盖 |

执行图时发生 `psycopg.Error`，Worker 抛出异常并保留待处理命令。当前 echo 的其他执行异常以 `execution_failed` 结束。发生故障时先核对命令、状态、事件和 Checkpoint，勿直接创建新 Run。

[echo 恢复](../../../../ai-service/src/ai_service/workflows/echo.py) 固定 `thread_id = run_id`。已有状态先核对冻结输入，不匹配就拒绝。没有状态时从输入开始，有待执行节点时以 `None` 恢复，两者都显式使用 `durability="sync"`。图已结束时直接读取结果。三条路径都校验返回文本与输入一致。因此在最后一次 Checkpoint 后、`finish` 前崩溃，重启仍能发布原结果。该判断仅适用于确定性 echo。

## 迁移与兼容

[迁移入口](../../../../ai-service/src/ai_service/infrastructure/migrate.py)按版本执行应用 SQL 并校验 checksum。已应用的文件保持不变，变更追加新版本。Checkpoint 内部表由 `saver.setup()` 单独初始化。

修改 State、Node 名称、workflow 版本或 Saver 依赖时，明确旧 Run 可以直接恢复、需要迁移还是应阻断。用旧 Checkpoint fixture 和[真实 PostgreSQL 用例](../../../../ai-service/tests/test_postgres.py)验证，保留旧状态。

## 外部副作用（扩展时）

[ADR-0002](../../../architecture/ai-service/decisions/0002-ledger-and-checkpoint.md)区分 Checkpoint 和 Operation Ledger。按[调用恢复顺序](../../../architecture/ai-service/agent-runtime-architecture.md#外部请求中断后如何恢复)实现时，逐个验证以下提交边界。

1. `prepare` Node 返回稳定的操作身份、输入版本及 payload 摘要。确认对应 Checkpoint 已持久化后，下一步才可发起调用。修改内存 State 无法证明提交完成。
2. 在短事务中登记本次 attempt 与预算预留，提交后在事务外调用。重放沿用原操作身份，新 attempt 单独编号。Run 的 `Idempotency-Key` 只约束创建请求。
3. 保存完整响应引用与已知 usage，再返回 `response_ref`。重启先核对操作身份、输入和已存响应。供应商支持幂等键或状态查询时，由适配器核对并保留记录。

请求可能已送达但缺少响应时，将操作记为 `unknown` 并保留预留额度，禁止盲目重发。已有完整响应但费用缺失时，复用响应并单独标记费用未知。只有确认未发送且授权、预算和重试次数允许时才可重试。

[同步持久化](https://docs.langchain.com/oss/python/langgraph/checkpointers)约束 Checkpoint 的写入时机。它无法让本地事务覆盖供应商调用，也无法保证只计费一次。

## 人工等待、取消与扩容（扩展时）

- 回答须绑定原 Run、当前等待身份和输入版本。应用先校验权限与幂等，拒绝过期或不匹配的回答，再由 Worker [恢复节点](workflow-and-state.md#interrupt扩展时)。等待期间释放数据库事务，另验是否释放执行槽。
- 取消与发布按应用事务顺序裁定。先取消时，迟到响应只写调用记录。先发布时，不回写为取消。
- 扩容前补齐按 Run 领取、心跳、fencing 和旧执行者隔离。现有会话锁只允许单 Worker。
