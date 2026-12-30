# AI 服务工程规范

[全栈架构](../../architecture/README.md#当前链路)说明现有 Run 如何执行，[技术基线](architecture/technology-baseline.md#能力状态与启用条件)区分已实现与待接入的能力。标有「扩展时」的规则只在接入该能力时适用，无需提前建模块或安装 SDK。

## 按任务读取

修改代码时共用[代码质量](../common/code-quality.md)和 [Python 写法](../common/python.md)。按改动选择下表中的专项规范。

| 任务 | 重点 |
|---|---|
| 首次接入、升级依赖或更换存储 | [技术选型与版本来源](architecture/technology-baseline.md) |
| 调整模块、导入或依赖注入 | [分层与文件组织](standards/layer-and-file-organization.md) |
| 修改 Python 类型、同步调用或异常处理 | [运行时数据与错误边界](standards/python-development.md) |
| 编排 Node、路由、并行分支或人工等待 | [Workflow 与 State](standards/workflow-and-state.md) |
| 修改 Worker、事务、迁移、恢复或外部调用幂等 | [Checkpoint 与副作用](standards/checkpoint-and-effects.md) |
| 接入模型、prompt、工具、MCP 或 RAG | [模型与工具](standards/model-and-tools.md) |
| 修改 HTTP、事件、产物发布或日志 | [API、事件与产物](standards/api-events-and-artifacts.md)和[跨端契约](../../contracts/README.md) |
| 选择回归测试、故障注入、回放或评测 | [测试与 Evals](testing/testing-and-evals.md) |
| 仅调整工程文档 | [公共验证范围](../common/README.md#验证范围) |

设计取舍见 [Runtime 架构与 ADR](../../architecture/ai-service/agent-runtime-architecture.md)。安装、启动与检查命令见 [AI README](../../../ai-service/README.md) 和 [Makefile](../../../ai-service/Makefile)。
