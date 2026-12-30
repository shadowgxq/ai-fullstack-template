# 后端分层与事务

## 依赖方向

涉及业务数据读写时，依赖方向为 `api/v1 → services → repositories → models`。API 装配依赖时可以构造 repository 和 service，业务路由本身不能绕过 service 操作数据库。`schemas` 和 `core` 不反向依赖业务。

## 各层职责

| 层 | 决定什么 | 边界 |
|---|---|---|
| `api/v1` | 路由、输入校验、调用 service、映射公开响应 | 不做业务计算、ORM 查询或事务提交 |
| `api/dependencies.py` | 解析凭证、确认身份、装配共享依赖 | 资源权限由具体用例判断 |
| `services` | 用例编排、资源授权、跨字段业务规则、事务及结果 | 不接收 HTTP Request/Response，不直接写 ORM 查询 |
| `repositories` | 参数化查询及 `add/flush/refresh`，返回内部实体或标量 | 不做业务决策，不依赖 HTTP schema，不提交或回滚 |
| `models` | 表结构、字段、约束与 ORM 映射 | 不调用服务或处理 HTTP 序列化 |
| `schemas` | 请求、响应类型和可公开字段 | 不持久化数据，不判断权限 |
| `core` | 配置、会话、安全原语、异常、日志等基础能力 | 不导入 API、service、repository 或业务模型 |

`/health`、`/ready` 和 OpenAPI 属于运维或协议入口。[就绪探针](../../../../backend/app/api/v1/health.py)可直接检查已迁移表与 Redis，不处理业务查询或执行迁移。

## 事务与正确性

需要数据库的请求通过 [`get_db`](../../../../backend/app/core/session.py) 取得 Session。service 复用注入的 repository，以 `transaction(db)` 划定一次用例的提交或回滚范围。资源权限在实际读写处检查，已登录的用户仍需证明有权访问目标资源。

以[注册](../../../../backend/app/services/auth_service.py)为例，两个并发请求可能都查到用户名可用。最终由数据库唯一约束裁定。service 捕获 `IntegrityError` 时先完成回滚，再核对同名用户是否确实存在。只有确认冲突才返回用户名已占用，其他数据库错误继续抛出。

- 查询使用绑定参数。列表在数据库端限制条数、稳定排序并按需分页。索引依据筛选、排序与唯一性设计。
- 数据库回滚不能撤回已执行的 Redis 写入或远端调用。跨系统操作要说明失败顺序、重试、补偿或消息交付方式，满足成功条件后才返回成功。
- 先复用已有领域服务和查询。需要跨模块替换时再提取小接口，避免为简单资源预建 `BaseRepository` 或通用 CRUD 框架。

[架构检查](../../../../scripts/check_architecture.py)覆盖部分静态导入与 repository 的提交、回滚调用。权限、查询行为和并发冲突仍需[对应测试](python-development.md#按改动选择测试)。

路由装配和事务生命周期分别参考 [FastAPI 多文件应用](https://fastapi.tiangolo.com/tutorial/bigger-applications/)与 [SQLAlchemy Session](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)。由 service 管理事务是本仓库的分工。
