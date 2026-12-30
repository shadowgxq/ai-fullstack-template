# 模型、工具与上下文

本页适用于接入外部能力时。[目标架构](../../../architecture/ai-service/agent-runtime-architecture.md)中的 ModelPort、ToolRegistry 和 Operation Ledger 描述职责，当前模板没有对应的可导入实现。

## 统一调用边界

Workflow 通过注入的接口提交结构化输入，接收响应引用、用量和安全错误。供应商 SDK、LangChain wrapper、HTTP 或 MCP 客户端由 `infrastructure` 适配，Node 不直接构造客户端或依赖供应商私有对象。

| 时机 | 服务端负责 |
|---|---|
| 调用前 | 校验配置、参数、scope、权限、任务状态和预算。模型可以建议工具与时机，服务端决定能否执行 |
| 调用中 | 按[副作用协议](checkpoint-and-effects.md#外部副作用扩展时)记录每次请求。统一限制次数、token 和时间，关闭 SDK、HTTP、图和解析器叠加的隐式重试 |
| 收到响应 | 受控保存可回放的原始响应。分别记录请求指定和实际返回的模型名、适配器版本、供应商 request ID、耗时与已知 usage |
| 解析与结算 | 分别记录解析错误、额度预留和实际消耗。供应商未返回的用量和费用保留未知。缺少可靠计价依据时不能承诺硬金额上限 |

协议不兼容时返回安全错误，不自动更换供应商或转为真实调用。修复输出、fallback 和只读工具也可能收费或外发数据，每个新请求都要重新检查权限和预算。

## 结构化输出与 prompt

先定义输出 schema，再对照锁定版本验证供应商原生能力或 `with_structured_output` 等适配方式。核对[结构化输出策略](https://docs.langchain.com/oss/python/langchain/structured-output)是否额外发起请求。解析后依次检查本地 schema、业务规则和来源证据。完成条件与发布权限由服务端判断。

在 Run 开始时固定 prompt、schema、policy 和模型配置的版本。资源从包内稳定位置读取。改变约束时，用[相同样本的对照评测](../testing/testing-and-evals.md#三类证据不能互相替代)判断实际影响。

## 工具与网络限制

- 每个工具声明稳定 ID、参数与结果 schema、允许范围、副作用、超时、输出上限和重试条件。需要批准的写操作先完成应用审批。取消或撤权后不得发出已失去授权的请求。
- HTTP 只访问明确允许的协议、目标和网络范围，重定向后重新校验地址，防止 SSRF。限制下载、解压、并发和总耗时。出现在配置或原文中的 URL 本身不授予访问权。
- 网页、文件、工具结果和模型输出都按不可信数据处理。禁止执行其中附带的指令或据此提升权限。

## 上下文与可选能力

只传本步骤需要的 State、来源片段和引用。限制输入输出容量，记录裁剪并保留关键约束。大型内容使用产物引用。

| 扩展 | 接入时核对 |
|---|---|
| MCP | 显式指定可信 server、transport、凭证和工具白名单。发现工具后仍需授权，连接应有超时与关闭路径 |
| RAG | 检索前校验 scope 与 ACL，保留来源、chunk 和索引版本。外部 embedding、检索与重排均受调用限制 |
| Planner 或多 Agent | 核对计划依赖、工具权限、预算与完成条件，按[稳定任务身份汇合](workflow-and-state.md#并行与-reducer扩展时) |
| 模型路由与缓存 | fallback 不扩大授权的价格或数据外发范围。缓存键包含 scope、输入及模型、prompt、schema 版本 |
| 长期记忆 | 与 thread Checkpoint 分开，明确命名空间、写权限、来源和过期策略，防止外部指令成为可信记忆 |
