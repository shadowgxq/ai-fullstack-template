# 跨端设计入口

先确定交付给哪个客户端。手机浏览器使用 Web 规范，微信小程序使用微信宿主规范。两端可以共用品牌色，布局、导航与控件分别设计。

| 目标 | 设计稿、视觉规范与交接 | 实现与验证 |
|---|---|---|
| Web | [Web 设计](../../frontend/design/README.md) | [Web 任务路径](../engineering/frontend/README.md#任务路径) |
| 微信小程序 | [小程序设计](../../miniprogram/design/README.md) | [小程序任务路径](../engineering/miniprogram/README.md#任务路径) |
| 共享颜色 | [配色来源与变更范围](tokens.md) | [深浅主题验证](design-handoff.md#深浅主题的设计表达) |
| 跨端需求 | [设计交接](design-handoff.md#交接与读取) | [交付流程](../engineering/workflow/delivery.md)、[工具入口](../engineering/workflow/tooling.md) |

同一需求共用[产品要求](../product/README.md)和交付计划。各端在自己的 `design/` 中保存设计库、素材和需求设计记录。新增客户端时，按实际需要建立设计目录并在此登记。工程规范统一放在 `docs/engineering/<端>/`。
