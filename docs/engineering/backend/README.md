# 后端工程规范

本端目录以 `backend/` 为根，`app/` 指 [backend/app](../../../backend/app/)。修改 Python 代码时，结合[公共代码质量](../common/code-quality.md)、[Python 写法](../common/python.md)和[后端实现与测试](standards/python-development.md)阅读下表相关项。

| 要解决的问题 | 入口 |
|---|---|
| 新增资源或接口，需要哪些步骤 | [实现顺序](standards/implementation-workflow.md) |
| 权限、查询、事务分别放哪一层 | [分层与事务](standards/layer-definition.md) |
| 如何命名、新增或移动模块 | [文件组织](standards/file-organization.md) |
| 路由、鉴权和错误怎样对外表达 | [API 与错误处理](standards/api-and-error-contract.md)、[跨端契约](../../contracts/README.md) |
| 怎样配置连接、迁移表结构、处理 Redis 故障 | [基础设施](standards/infrastructure.md)、[公共数据约束](../common/README.md#数据与依赖) |
| 技术选型或执行模型能否改变 | [技术基线](architecture/technology-baseline.md) |

安装、启动和检查命令见[后端 README](../../../backend/README.md)。仅修改文档时遵循[公共验证范围](../common/README.md#验证范围)。
