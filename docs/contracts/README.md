# 跨端契约

字段和响应模型由提供方的路由及 Pydantic schema 定义。本页说明客户端如何使用这些接口。两项服务都使用 Bearer 凭证，凭证的签发方、访问范围和响应格式各不相同。

| 提供方 | 调用方 | 成功响应 |
|---|---|---|
| [业务后端](generated/backend.openapi.json) | Web、微信小程序和测试客户端 | 认证接口返回 `{code, message, data}`，成功时 `code=0` |
| [AI 服务](generated/ai-service.openapi.json) | 持有服务凭证的可信调用方，模板使用 [smoke 客户端](../../scripts/smoke.py) | 直接返回 Run 快照、事件列表或结果对象 |

两个服务的 `/health` 只表示进程存活。`/ready` 检查各自依赖，失败时返回 503。AI API 就绪也不能证明 Worker 正在处理任务。

## 认证与字段错误

[认证路由](../../backend/app/api/v1/auth.py)的前缀为 `/api/v1/auth`。注册和登录提交 JSON，只接收 `username` 和 `password`。用户名为 1–50 个字符，不能全为空白，首尾空格属于账户标识。密码不能为空，按 UTF-8 编码后最多 72 字节，见[输入校验](../../backend/app/schemas/auth.py)。

| 操作 | 成功时 | 客户端需要区分的情况 |
|---|---|---|
| `POST /register` | 返回用户 `id` 和 `username` | 重名时返回 HTTP 400，业务码 `40001`，提示换名。注册成功还需要登录才能取得凭证 |
| `POST /login` | 返回 `access_token` 和 `token_type` | HTTP 401 且业务码为 `40101` 表示用户名或密码错误。HTTP 429 且业务码为 `42901` 表示暂时锁定，提示稍后再试，不自动重试 |
| `GET /me` | 返回当前用户的 `id` 和 `username` | 凭证无效或已撤销时，失效处理只影响发起请求的会话 |
| `POST /logout` | 撤销当前凭证，`data` 为 `null` | 请求必须携带 Bearer。已过期或无法解码的 token 按幂等成功处理，撤销写入失败不能报告成功 |

`me` 和 `logout` 使用 `Authorization: Bearer <token>`。错误处理先看 HTTP 状态，再按[业务码对照表](../engineering/backend/standards/api-and-error-contract.md#错误映射)区分原因。401 带 Bearer challenge。

限流或撤销服务不可用时，后端返回 503，客户端保留已有会话。用户主动登录或登出时，页面显示失败提示。Web 在启动时[重新校验会话](../../frontend/src/features/auth/model/auth.session.ts)，此时遇到 503 会静默保留本地会话。

422 的 `data` 是字段错误列表，每项只含 `loc`、`type`、`msg`。客户端可据此定位字段，不能依赖原始输入或内部校验上下文。Web 将字段错误保留在 `ApiError.details` 中。[Web 认证用例](../../frontend/src/features/auth/model/auth.api.test.ts)覆盖重名、登录锁定与登出失败。

## 小程序消费者

[小程序网关](../../miniprogram/src/shared/api/gateway.ts)使用已有账户登录，支持读取用户和登出。请求地址与传输层独立于 Web。登录和 `/health` 不带 token，健康检查直接读取 `status`。迟到的 401 不能清空新会话，详见[小程序 API 用例](../../miniprogram/tests/api.test.ts)。

`Taro.login` 只取得微信 code。后端尚未提供微信身份交换、账户绑定或业务上传接口。

## Run 与事件

[AI API](../../ai-service/src/ai_service/api/app.py) 的前缀为 `/api/v1`。Run 接口使用服务凭证，从服务配置确定 `scope`。业务用户的 token 不能直接访问 Run，客户端自报的租户或用户 ID 不参与授权。

| 操作 | 调用约定 |
|---|---|
| `POST /runs` | 传入 `Idempotency-Key` 和工作流输入。返回 HTTP 202 与当前快照，处理可能尚未开始 |
| `GET /runs/{run_id}` | 快照包含输入、输出、状态、错误码和 `last_sequence`，字段见[公开 DTO](../../ai-service/src/ai_service/api/schemas.py) |
| `GET /runs/{run_id}/events?after=0` | 返回序号大于 `after` 的 JSON 事件，按升序排列，每次最多 100 条。下次传入已处理的最后一个 `sequence` |
| `GET /runs/{run_id}/result` | 只有 `completed` 可读，其他状态返回 409。已写入的终态结果不可覆盖 |

创建时幂等键由 1–128 个可打印的非空格 ASCII 字符组成。请求示例为 `{"workflow":"echo.v1","input":{"text":"hello"}}`。`workflow` 默认是 `echo.v1`，文本为 1–2000 个字符，两层对象都拒绝额外字段。服务按键排序后对工作流版本和输入计算摘要。同一 scope 内，同键同内容返回原 Run 的当前快照，同键不同内容返回 409。

Run 从 `queued` 进入 `running`，再以 `completed` 或 `failed` 结束。当前用 JSON 轮询，断线后可用快照的 `last_sequence` 校准进度。空事件列表只说明该游标之后没有可读事件。查询结果是否可用以快照状态为准。

AI 错误使用 FastAPI 的 `detail` 字段。认证失败返回 401，不存在或超出 scope 返回 404，字段校验失败返回 422，存储不可用返回 503。公开接口不返回 Graph State、数据库行或供应商原始响应。

## 生成与校验

修改提供方后，从仓库根目录按影响范围更新。审查[生成快照](generated/)和[小程序类型](../../miniprogram/src/shared/api/schema.generated.ts)的差异，不手工修改生成文件。

| 范围 | 更新 | 只读检查 |
|---|---|---|
| 仅业务后端 | `python3 scripts/export_contracts.py --service backend` | 同一命令追加 `--check` |
| 仅 AI 服务 | `python3 scripts/export_contracts.py --service ai-service` | 同一命令追加 `--check` |
| 两个提供方 | `make contracts` | `make contracts-check` |
| 后端快照更新后的小程序 | `pnpm --dir miniprogram contracts` | `pnpm --dir miniprogram contracts:check` |

生成结果一致只能说明文件与输入同步。语义变化还要验证提供方的实际响应、直接消费者的解析和失败处理。
