# Manager 项目接入

从[当前计划](plan.yaml)定位需求、输入、依赖与批次，再到[活动 Change](../openspec/changes/) 查具体设计、任务和验证记录。模板保留空计划，使用方从[产品需求](../docs/product/README.md)开始安排交付。

| 要做的事 | 读取位置 |
|---|---|
| 建立或修订计划 | [技术方案](../docs/architecture/README.md#业务技术方案)、[跨端契约](../docs/contracts/README.md)、[计划格式与检查](../docs/engineering/workflow/tooling.md#计划与检查入口) |
| 执行、审查和更新进度 | [交付分工](../docs/engineering/workflow/delivery.md#一个需求一个跨端交付单元)与[验证要求](../docs/engineering/workflow/delivery.md#验证与同步) |
| 安装 Manager 或核对 OpenSpec 版本 | [工具入口](../docs/engineering/workflow/tooling.md) |
| 处理已完成的 Change 和历史记录 | [归档与剪枝](../docs/engineering/workflow/tooling.md#显式归档与剪枝) |

恢复任务时，只读取授权范围内的计划、进度、任务、执行证据和当前实现。复用仍然有效的验证结果，由协调会话核实后更新共享进度。保留原有 `runtime` 与归档记录，工具升级不会自动迁移计划或改变验收结论。
