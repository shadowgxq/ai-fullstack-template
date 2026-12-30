# AI 服务的 API、事件与产物

## API 与 DTO

[API 工厂](../../../../ai-service/src/ai_service/api/app.py)为 Run 接口校验 Bearer 凭证。[RunService](../../../../ai-service/src/ai_service/application/runs.py) 用服务配置中的 scope 创建或读取资源，调用方不能通过请求体改写 scope。API 只接收命令和查询，客户端断开不会取消任务。

- [公开 DTO](../../../../ai-service/src/ai_service/api/schemas.py) 显式映射输入与结果，路由声明 response model、稳定的 operation ID、鉴权、状态码和错误说明。内部 State、数据库行和供应商响应不得直接对外返回。
- 成功响应直接使用 DTO，错误沿用 FastAPI 的 `detail` 字段。同键冲突和结果不可读都可能返回 `409`，消费者应结合操作区分。数据库不可用返回 `503`，鉴权失败不能靠重试放行。
- 增加状态或改变字段时，一起更新存储与迁移、DTO、直接消费者和语义测试。按[跨端契约](../../../contracts/README.md)在隔离配置下导出和检查 [OpenAPI](../../../contracts/generated/ai-service.openapi.json)，生成文件禁止手改。

## 事件与断线续读

当前接口轮询 JSON。每次请求带 `after`，只取该 Run 中序号更大的已提交事件，按 `sequence` 升序返回。客户端记录已处理的序号，必要时用快照和 `last_sequence` 校准。序号随[状态事务](checkpoint-and-effects.md#当前必须保持的不变量)持久化，禁止用计时器或进程内计数模拟进度。

扩展 SSE 时遵循 [ADR-0003](../../../architecture/ai-service/decisions/0003-api-events-contract.md)。事件 ID 对应可续读位置，重复事件可去重，游标过期时要求重取快照。快照只声明本次读取已覆盖的序号，不能另查一次最大值拼接。

为慢消费者设置有界缓冲、心跳和断线清理。连接不占用长事务或充当队列。流关闭后仍从应用状态判断任务是否结束。只推送公开事件，禁止转发图内部事件、供应商 token 或内部推理。

## 产物与发布（扩展时）

按 [ADR-0004](../../../architecture/ai-service/decisions/0004-immutable-delivery.md)保存不可变的 Candidate、Audit 和 Delivery。正文、hash、schema 版本、scope 和引用须能互相核对。修订生成新版本。

1. Worker 在持久存储中原子写完正文，再登记可读引用。文件和数据库分别提交，为中断后的孤立文件设计清理和重试。不能只存容器临时目录。
2. Audit 绑定实际结果与策略的 hash。Release Gate 在提交正式引用时再查权限、取消意图和输入版本。
3. API 只读授权产物，逐项校验 scope、类型和发布资格。禁止按任意路径下载或仅凭相同 scope 读取草稿。拆分主机前先接入共享存储。

## 错误与观测

[Worker 日志](../../../../ai-service/src/ai_service/infrastructure/logging.py)采用 JSON，失败记录关联 `run_id`、安全错误码和异常类型。formatter 只输出允许的上下文字段，调用者仍要保证消息本身安全。API 沿用 Uvicorn 日志。

接入 metrics 或远端 tracing 后，按需关联节点、操作和 attempt。原始响应放在受控存储。观测适配器要能脱敏、限量和降级。即使 trace 丢失，也必须保留应用事件与调用记录。判断是否重试只依据[持久化证据](checkpoint-and-effects.md#外部副作用扩展时)。
