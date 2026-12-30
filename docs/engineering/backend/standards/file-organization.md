# 后端文件组织

路径相对 `backend/`。先按[分层职责](layer-definition.md#各层职责)确定代码归属，再按资源域命名。沿用[公共 Python 命名](../../common/python.md#命名与类型)，数据库表用复数 `snake_case`，schema 类型用对象或动作加用途，如 `RegisterRequest`、`TokenResponse`。

| 内容 | 位置 | 现有示例 |
|---|---|---|
| 资源路由 | `app/api/v1/<域>.py` | [auth.py](../../../../backend/app/api/v1/auth.py) |
| HTTP 身份和共享依赖 | `app/api/dependencies.py` | `get_current_user`、`get_access_token` |
| 业务编排 | `app/services/<域>_service.py` | [auth_service.py](../../../../backend/app/services/auth_service.py) |
| 业务 Redis 操作与可选缓存 | `app/services/<域>_redis_service.py`、`cache_service.py` | [auth_redis_service.py](../../../../backend/app/services/auth_redis_service.py) |
| ORM 存取 | `app/repositories/<域>_repository.py` | [user_repository.py](../../../../backend/app/repositories/user_repository.py) |
| ORM 表模型 | `app/models/<域>.py` | [user.py](../../../../backend/app/models/user.py) |
| 请求和响应 | `app/schemas/<域>.py` | [凭证与用户](../../../../backend/app/schemas/auth.py) |
| 通用响应 | `app/schemas/response.py` | `ApiResponse`、`success_response` |
| 配置、连接、安全、异常、日志和中间件 | `app/core/`，按职责命名 | `config.py`、`redis_client.py` |
| 迁移与测试 | `alembic/versions/`、`tests/test_<目标>.py` | [建表迁移](../../../../backend/alembic/versions/)、[认证测试](../../../../backend/tests/test_auth_api.py) |

每个资源域只建有实际职责的模块。多个子域混在一个文件时，在所在层按子域拆分。`__init__.py` 只聚合包出口。路由可先在 `api/v1/__init__.py` 汇总，再由 `main.py` 注册。

领域纯函数就近放在所属模块。只有不依赖具体业务的基础能力才进入 `core`。
