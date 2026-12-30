# 后端技术基线

后端采用同步 FastAPI 和 SQLAlchemy。服务边界见[全栈架构](../../../architecture/README.md)，应用内依赖和事务见[分层规范](../standards/layer-definition.md)。

| 领域 | 当前选择 | 核对位置 |
|---|---|---|
| 环境 | Python ≥3.12，本地、Docker 和 CI 以 3.12 为基线。使用 uv 和独立锁文件冻结安装 | [pyproject.toml](../../../../backend/pyproject.toml)、[uv.lock](../../../../backend/uv.lock) |
| HTTP | FastAPI 同步业务路由、Pydantic v2、由提供方生成 OpenAPI | [应用入口](../../../../backend/main.py)、[路由](../../../../backend/app/api/v1/) |
| 持久化 | PostgreSQL、SQLAlchemy 2 同步 Session、psycopg2、Alembic | [会话管理](../../../../backend/app/core/session.py)、[迁移环境](../../../../backend/alembic/env.py) |
| 认证 | python-jose 签发和验证 JWT，bcrypt 处理密码，Redis 存储限流和撤销记录 | [安全函数](../../../../backend/app/core/security.py)、[认证存储](../../../../backend/app/services/auth_redis_service.py) |
| 工具 | Ruff、pytest。`check` 与 `lint` 不改源码，`format` 执行修复 | [Makefile](../../../../backend/Makefile) |

## 变更选型

沿用 FastAPI 依赖注入和 SQLAlchemy 查询接口。先评估实际缺口，再考虑额外的依赖注入框架或查询构建器。依赖统一由 uv 管理，不混用其他安装流程，也不预装未使用的驱动和认证库。

改用异步数据库时一并评审路由执行方式、驱动、Session 生命周期、事务与测试。只改路由声明无法消除同步 I/O 的阻塞。
