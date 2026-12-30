# 后端 Python 实现与测试

## Python 与 ORM

- 使用 `from app...` 绝对导入。业务路由用同步 `def`，通过 FastAPI 依赖装配当前请求的 service 和 repository。
- 表模型继承 [Base](../../../../backend/app/core/base.py)，使用 `Mapped` 和 `mapped_column`。核对 Python 类型、列的可空性、长度及唯一约束是否一致。
- service 可在进程内返回实体或标量。路由只公开契约字段，例如注册返回 `id` 和 `username`，不带 `password_hash`。需要独立表达复杂结果时再增加内部类型。

## 按改动选择测试

| 改动 | 能暴露问题的输入或断言 | 相邻用例 |
|---|---|---|
| 路由与 schema | 正常请求、非法凭证、错误头、UTF-8 字节上限、敏感内容不回显 | [认证流程](../../../../backend/tests/test_auth_api.py)、[边界测试](../../../../backend/tests/test_auth_boundaries.py) |
| service 与 repository | 权限拒绝、查询条件、提交失败、并发唯一冲突，验证外层事务仍能回滚 | [事务测试](../../../../backend/tests/test_auth_boundaries.py) |
| JWT 与 Redis | 撤销期限、登录计数窗口、缓存未命中、撤销持久化失败 | [安全函数](../../../../backend/tests/test_security.py)、[故障测试](../../../../backend/tests/test_redis_safe.py) |
| 依赖就绪 | 服务存活但业务表或 Redis 不可读 | [探针测试](../../../../backend/tests/test_readiness.py) |

不要 mock 掉被验证的规则或事务边界。[测试环境](../../../../backend/tests/conftest.py)使用 SQLite 和 FakeRedis。验证 PostgreSQL 约束、Redis 事务或实际过期行为时，使用对应的真实测试依赖。表结构变化还要核对[模型注册与迁移](infrastructure.md#模型注册与迁移)。

按[后端 README](../../../../backend/README.md)选择静态检查和测试。影响公共基础设施或无法收窄范围时，再扩大到本端完整检查。
