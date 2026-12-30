# Python 公共写法

适用于 `backend` 和 `ai-service`。通用原则见[公共代码质量](code-quality.md)。两个服务各自管理依赖、数据访问和事务。

## 命名与类型

- 模块、函数和变量用 `snake_case`，类用 `PascalCase`，常量用 `UPPER_SNAKE_CASE`。私有实现用 `_` 前缀。显式导入，避免 `import *`。
- 公开函数、Protocol 和可替换依赖标明参数与返回类型，`__init__` 返回 `None`。局部类型清楚时可依赖推导，跨模块契约不要用裸 `Any` 或无约束 `dict`。
- 纯数据按用途选择 `dataclass`、`TypedDict` 或明确类型。函数默认参数不用可变容器，dataclass 和 Pydantic 的可变字段用 `default_factory`。

## 数据校验

HTTP、配置和第三方响应等外部边界使用现有 Pydantic v2 schema，按锁定版本调用 `model_validate` 和 `model_dump`。`TypedDict` 和类型注解不做运行时校验。同一信任边界内已验证的对象无需逐层重验。

明确可空性、长度、枚举和额外字段的处理方式。需要拒绝类型转换的字段单独启用严格校验，保留 UUID、日期等现有 JSON 输入契约。区分 `None`、`0`、空字符串和空集合。协议时间带时区，精确金额用 `Decimal` 或约定的最小单位整数，序列化与舍入由提供方 schema 明确。

## I/O 与生命周期

- 纯规则不读取环境或访问网络。配置和客户端由入口或工厂注入，为连接池、文件和客户端提供关闭路径。包导入、schema 导出和离线测试不得发起外部调用。
- 同步 I/O 留在同步执行边界。`async def` 直接调用同步函数仍可能阻塞。改用异步时一起核对驱动、会话、资源释放和异常处理。
- 并发任务不共享可变事务会话，连接不跨进程复用，并发和重试均设上限。单个 AI Worker 的[同连接保护](../ai-service/standards/checkpoint-and-effects.md#当前必须保持的不变量)须保持完整。
- 捕获能够处理的具体异常，转换时保留原因。最外层隔离或记录边界才使用宽泛捕获，不能吞掉取消或框架控制信号。日志遵循[公共配置](README.md#配置与运行环境)。

## 项目适配

格式和导入检查以本端 Ruff 配置为准，版本查 `pyproject.toml` 和锁文件。无需为统一风格新增类型检查器。后端的 Session 与 ORM 见[后端实现](../backend/standards/python-development.md)，AI 的执行依赖与恢复数据见 [AI 实现](../ai-service/standards/python-development.md)。

命名、严格校验和执行边界分别参考 [PEP 8](https://peps.python.org/pep-0008/)、[Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) 与 [FastAPI 并发](https://fastapi.tiangolo.com/async/)，应用时保留现有契约。
