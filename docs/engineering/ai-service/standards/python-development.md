# AI 服务 Python 实现

通用类型和并发要求见 [Python 公共写法](../../common/python.md)。本端尤其要区分一次请求内的对象和进程重启后仍会读取的数据。

## 数据跨越边界时

| 位置 | 要核对的内容 |
|---|---|
| HTTP → 应用 | [Pydantic DTO](../../../../ai-service/src/ai_service/api/schemas.py) 校验请求。`RunService` 使用服务配置中的 scope，向 Store 传递规范化输入 |
| 数据库 → 执行器 | [Runner](../../../../ai-service/src/ai_service/agent_core/runtime.py) 拒绝未注册的 ID，只隔离顶层映射。执行函数校验持久化输入，嵌套值由工作流自行保护 |
| Checkpoint → 图 | 对照冻结输入检查历史状态。增加版本或变更 State 时明确[旧数据如何恢复](checkpoint-and-effects.md#迁移与兼容)，不能只修改 `TypedDict` |
| 图 → 应用 → HTTP | 在 workflow 中检查完成条件，Store 按允许的状态迁移写入，API 只返回[公开 DTO](api-events-and-artifacts.md) |

共享身份、错误与协议放在 [core](layer-and-file-organization.md#模块职责)，各层按需转换，避免维护多份含义相同的 Run 类型。

## 同步调用与异常

当前数据库路由使用 `def`。Worker 通过注入的执行函数调用图，不在 helper 或 Node 里另开 Saver 连接。连接失效与工作流本身出错的处理见[恢复规则](checkpoint-and-effects.md#当前必须保持的不变量)。

在外部适配器区分供应商失败、响应解析失败和业务资料缺失。保留原因，向调用者返回可处理的安全错误。新增人工等待或取消时，让控制信号到达调度层，避免被 Worker 的通用失败处理捕获。

按[测试与 Evals](../testing/testing-and-evals.md)核对实际经过的边界。
