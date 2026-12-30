# 后端 API 与错误处理

公开字段由路由和 Pydantic schema 定义，跨端语义见[契约](../../../contracts/README.md)。本页说明如何把业务结果映射为 HTTP 响应。

## 路由与校验

- 按资源域定义 `APIRouter` 和 `tags`，在 [main.py](../../../../backend/main.py) 中用 `include_router` 统一注册到 `/api/v1`。不兼容的新版本使用独立前缀，如 `/api/v2`，保留受支持的旧接口。
- 资源路径用复数名词，动作使用子路径。`GET` 查询，`POST` 创建或执行动作，`PUT` 和 `PATCH` 更新，`DELETE` 删除。过滤条件放在 query 参数中。
- 用 Path、Query 和 Body schema 声明类型、长度和范围。跨字段业务规则与资源授权按[分层规范](layer-definition.md)在实际操作处检查。
- 时间使用带时区的 ISO 8601，布尔值使用布尔类型，金额遵循提供方的精度和序列化约定。

## 业务响应

业务路由声明 `response_model=ApiResponse[T]`，通过 [`success_response`](../../../../backend/app/schemas/response.py) 返回 `code=0` 的响应。结构化数据用 Pydantic `BaseModel` 声明 `snake_case` 字段，路由只映射允许公开的内容。禁止直接返回 ORM 对象。`/health`、`/ready` 和 OpenAPI 使用各自的协议。

需要分页时，在 `schemas/response.py` 定义 `Paginated[T]`，包含 `list`、`total`、`page` 和 `page_size`，再包入 `ApiResponse`。分页由 service 编排，当前模板未内置该类型。

## 错误映射

业务失败抛出 [`BusinessException`](../../../../backend/app/core/exceptions.py) 或其子类，指定业务码、可公开的消息和 HTTP 状态，默认 HTTP 400。新增错误在同一模块分配业务码，由[统一处理器](../../../../backend/app/core/exception_handlers.py)返回对应的非成功 HTTP 状态。路由、service 和 repository 不手写错误字典或直接抛 `HTTPException`。

| 来源 | HTTP | 业务码 | 场景 |
|---|---|---|---|
| `UsernameAlreadyExistsException` | 400 | 40001 | 用户名已存在 |
| `LoginFailedException` | 401 | 40101 | 用户名或密码错误 |
| `TokenRevokedException` | 401 | 40102 | 凭证已撤销 |
| `LoginLockedException` | 429 | 42901 | 登录失败次数过多 |
| `RequestValidationError` | 422 | 42200 | 请求字段校验失败 |
| `AuthDependencyUnavailable` | 503 | 50301 | 无法检查或保存认证所需状态 |
| `StarletteHTTPException` | 原状态 | 状态码 × 100 | 框架 HTTP 错误，保留原响应头 |
| 未捕获异常 | 500 | 50000 | 只返回通用错误消息 |

一般错误的 `data` 为 `null`。422 只公开 `loc`、`type` 和 `msg`，过滤掉 `input` 和 `ctx`。401 保留 `WWW-Authenticate: Bearer`。响应和日志通过 `X-Request-ID` 关联。客户端如何消费字段错误见[认证与字段错误](../../../contracts/README.md#认证与字段错误)。

在 `responses` 中按适用范围声明错误。共用错误由路由组声明，特有错误写在对应操作上。[认证路由](../../../../backend/app/api/v1/auth.py)从业务异常生成注册重名和登录锁定的响应模型。两者都要求 `code`、`message` 和 `data`，业务码固定，`data` 必须为 `null`。[认证回归用例](../../../../backend/tests/test_auth_api.py)将实际响应与 OpenAPI 的必填字段、取值和适用操作逐项核对。

## 认证入口

[注册和登录](../../../../backend/app/api/v1/auth.py)接收 JSON。受保护的请求通过 `Authorization: Bearer <token>` 传递凭证，OpenAPI 声明 HTTP Bearer。读取当前用户使用 `Depends(get_current_user)`。[鉴权依赖](../../../../backend/app/api/dependencies.py)可以用 `HTTPException(401)` 表达缺失或无效的凭证。登出使用 `get_access_token` 提取凭证，再由路由解析并[执行撤销](infrastructure.md#凭证与撤销)。

接口变化时同步请求和响应 schema、错误声明及直接消费者。核对 `/docs` 中的定义和 HTTP 实际响应，按[契约说明](../../../contracts/README.md)导出并校验快照。
