# Workflow 与 State

[`echo.py`](../../../../ai-service/src/ai_service/workflows/echo.py) 用 `StateGraph` 连接 `START → echo → END`。Worker 注入 Checkpointer，[恢复规则](checkpoint-and-effects.md#当前必须保持的不变量)决定从哪里执行。

已知步骤用固定图表达。步骤需要动态生成时再引入 Planner。拆分多 Agent 要有独立的上下文、权限或验证职责。分派、图内调度与对外发布各有入口，避免在 Runner 中再写一套流程。

## Node 与路由

每个 Node 用类型和必要的简短说明交代读写字段、副作用、错误、重放条件和退出条件。

- Node 返回局部更新，避免原地修改 State 和嵌套容器。纯转换与[外部调用](model-and-tools.md)分开。
- builder 只注册节点、连接边和编译图，装配时不请求网络。一次互斥决策选择静态边、条件边或 `Command` 中的一种。静态边和 `Command(goto=...)` 并存可能让两条路径都执行。
- 循环显式限定业务退出条件、次数和时间。`recursion_limit` 只防止图无限推进，另行控制 token 和费用。
- 到达 `END` 后仍由程序核对输出和完成条件。涉及审核时，发布前还要校验确切的候选内容与证据。

框架行为对照[锁定版本](../../../../ai-service/uv.lock)和 [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) 验证。

## State 的归属

| 数据 | 存放位置 |
|---|---|
| 节点恢复需要的小型数据 | 显式 Graph State，如 `TypedDict`。说明可缺省性、敏感性、序列化方式与兼容性 |
| Run、幂等键、命令、公开事件及后续的调用记录 | 应用数据库 |
| 客户端、连接、锁、凭证和 callable | 运行时注入，禁止写入 Checkpoint |
| 大型原始响应、文件和正式产物（扩展时） | Artifact Store，State 只保留 ID、hash、schema 版本等引用 |
| HTTP 输入与公开结果 | [专用 DTO](api-events-and-artifacts.md#api-与-dto) |

## 并行与 reducer（扩展时）

- 分派时保存预期任务集合。各分支写独立字段或按稳定 task ID 返回结果。汇合时显式检查是否收齐，需全员完成时使用 join。
- 共享字段声明纯 reducer，定义顺序、去重和冲突策略。简单拼接列表无法去重。用乱序、重放和迟到结果验证旧 attempt 不会覆盖新结果。
- Subgraph 显式映射输入输出和 Checkpoint namespace。只传所需上下文，沿用原授权、预算和发布约束。

## interrupt（扩展时）

先定义[等待状态和回答契约](checkpoint-and-effects.md#人工等待取消与扩容扩展时)，再接入 `interrupt()`。继续同一等待使用原 `thread_id` 和 `Command(resume=...)`。恢复会从 Node 开头重新执行，等待前的副作用必须可安全重放。

不得吞掉 `GraphInterrupt`。存在历史 Checkpoint 时，调整同一 Node 内多次 interrupt 的顺序需验证旧回答仍匹配。具体行为见 [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)。
