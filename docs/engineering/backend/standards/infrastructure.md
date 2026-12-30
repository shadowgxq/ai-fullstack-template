# 后端基础设施

## 配置与会话

配置只经 [Settings](../../../../backend/app/core/config.py) 读取。数据库、Redis 和认证使用同一配置入口，环境变量见[后端 README](../../../../backend/README.md)。[会话模块](../../../../backend/app/core/session.py)负责创建 engine 和 Session 工厂。`get_db` 在请求结束时关闭 Session，写操作遵循[事务规范](layer-definition.md#事务与正确性)。

## 模型注册与迁移

已有 `users` 初始迁移，首次安装只升级到当前版本。新增模型时核对 [Alembic 环境](../../../../backend/alembic/env.py)和[测试配置](../../../../backend/tests/conftest.py)都已导入该模型，否则 `Base.metadata` 可能遗漏表。审查自动生成的迁移、索引与约束，在测试库验证升级。生产路径不得使用 `create_all` 代替迁移。

注意两个目录的命令区别。[后端 Makefile](../../../../backend/Makefile) 中的 `make migrate m="add field"` 生成迁移，`make upgrade` 应用迁移。[根 Makefile](../../../../Makefile) 中的 `make migrate` 会依次升级后端和 AI 服务的数据库。

## Redis 故障处理

[Redis 客户端](../../../../backend/app/core/redis_client.py)限制连接和读写超时。按数据用途选择装饰器。

| 用途 | 调用入口 | Redis 不可用时 |
|---|---|---|
| 用户资料等可选缓存 | [`redis_safe`](../../../../backend/app/services/cache_service.py) | 读按未命中处理并回源，写可跳过。缓存命中不授予权限 |
| 登录失败计数、锁定检查、凭证撤销与查询 | [`redis_required`](../../../../backend/app/services/auth_redis_service.py) | 抛出 `AuthDependencyUnavailable`，由 [HTTP 处理器](api-and-error-contract.md#错误映射)返回错误 |

登录失败计数用事务 pipeline 一起执行 `INCR` 和 `EXPIRE NX`。首次失败开始计时，后续失败不延长窗口，登录成功后清除计数。

## 凭证与撤销

- [凭证 schema](../../../../backend/app/schemas/auth.py)按[认证契约](../../../contracts/README.md#认证与字段错误)校验用户名和密码。保留用户名中的有效空格，密码超出 bcrypt 字节上限时拒绝请求，禁止截断。
- [安全函数](../../../../backend/app/core/security.py)使用 bcrypt 处理密码，用 python-jose 签发和校验 JWT。密钥、算法和有效期来自配置。校验 `sub`、`exp`、`jti` 后，鉴权依赖检查用户 ID 范围和撤销状态，再查缓存或数据库。
- 登出时按 token 剩余有效期保存 `jti`，不存原始 token。已提供但已失效或过期的 token 可幂等登出。有效 token 的撤销写入失败时，不能报告登出成功。

## 请求日志

[请求中间件](../../../../backend/app/core/middlewares.py)校验传入的请求 ID，缺失或非法时生成新 ID。日志记录请求 ID、方法、路径、状态码和耗时。Redis 故障只记录操作名与异常类型，未捕获异常只记录安全诊断字段。遵循[公共日志约束](../../common/README.md#配置与运行环境)，不记录 SQL 参数、原始异常正文或凭证。
