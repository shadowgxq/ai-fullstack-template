# 微信小程序工程规范

目标包为 [miniprogram/](../../../miniprogram/)，只面向微信小程序。开始开发前先核对[公共代码质量](../common/code-quality.md)与本端[开发规范](standards/development.md)。安装、监听编译和命令见[小程序 README](../../../miniprogram/README.md)。

## 任务路径

| 当前任务 | 从哪里开始 |
|---|---|
| 工程初始化、依赖升级、构建配置 | [技术基线](architecture/technology-options.md) |
| 新页面、导航或关键交互 | 确认 PRD 后按[交付流程](../workflow/delivery.md#流程概览)设计，核对[移动 UI](../../../miniprogram/design/ui-spec.md)和[设计交接](../../../miniprogram/design/design-handoff.md) |
| 已有设计或局部修改 | 已有稿核对微信宿主、状态和接受范围后用 `design-to-code`。小型样式或文案修复可沿用基线，先查[组件清单](components/component-inventory.md) |
| 页面返回、跨 Tab 传参、前后台切换 | [导航与生命周期](standards/development.md#页面与生命周期) |
| API、认证、选图或上传 | [请求与会话](standards/development.md#请求与会话)、[小程序契约](../../contracts/README.md#小程序消费者)和对应提供方 schema |
| 主题、图标或尺寸 | [移动 Token](../../../miniprogram/design/tokens.md)与[设计入口](../../../miniprogram/design/README.md)。修改共享颜色时补[配色政策](../../design/tokens.md) |
| 自动检查或设计验收 | [运行与验收](guides/runtime-and-verification.md)。对照设计时用 `design-qa`，Skill 来源见[工具入口](../workflow/tooling.md#全局-skill-与共用协议) |
| 仅文档 | [公共验证范围](../common/README.md#验证范围) |

Web 与小程序共享产品和服务契约，各自维护宿主、组件和构建配置。跨端任务按[同一 Change](../workflow/delivery.md#一个需求一个跨端交付单元)组织。
