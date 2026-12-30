# Web 前端工程规范

本目录的 `src/` 指 [frontend/src/](../../../frontend/src/)。页面需求查[产品文档](../../product/README.md)，设计资产查 [Web 设计入口](../../../frontend/design/README.md)，安装和检查命令查 [Web README](../../../frontend/README.md)。

## 任务路径

| 当前任务 | 从哪里开始 |
|---|---|
| 复制模板后清理示例或重建视觉体系 | 仅在显式调用 `project-init` 时执行[初始化指南](guides/project-bootstrap.md#复制模板后的视觉初始化) |
| 新页面、布局、导航或关键交互 | 确认 PRD 后按[交付流程](../workflow/delivery.md#流程概览)完成设计，核对 [Web 交接要求](../../../frontend/design/design-handoff.md) |
| 已有适用的 Figma 或 Pencil 稿 | 核对来源、状态覆盖和已接受范围，使用 `design-to-code`。在 OpenSpec 下绑定当前 Change 和 task ID |
| 文案、局部样式或不改变结构与关键交互的小修 | 沿用有效基线，定向修改和验证，可跳过完整制稿 |
| 明确制作或修改 Pencil 稿 | 按授权使用 `pencil-design`，先核对[资产登记](../../../frontend/design/README.md#资产登记) |
| 对照设计验收实现 | 用 `design-qa` 核对指定页面、状态与适配，记录证据。修复和公共库修改需另有授权 |

设计 Skill 和共用协议见[工具入口](../workflow/tooling.md#全局-skill-与共用协议)。页面与交互任务按范围读取 [UI 规范](../../../frontend/design/ui-spec.md)、[Token 政策](../../../frontend/design/tokens.md)和 [UI 状态](standards/accessibility-and-ui-states.md)。

## 按影响面读取

| 改动 | 专项规范 |
|---|---|
| TypeScript 或 TSX 代码 | [公共代码质量](../common/code-quality.md)和[前端编码与验证](standards/frontend-development.md) |
| React 状态、Hook、请求或性能 | [React 规则](standards/react-patterns.md)。涉及 API 时补[跨端契约](../../contracts/README.md) |
| 选择、扩展或新增 UI | 先查[组件清单与源码](components/component-inventory.md)，再按[组件治理](components/components.md)判断归属，按[组件 API](standards/component-definition.md)定义交互 |
| 拆分、移动文件或调整导出 | [抽取方法](components/components.md#抽取方法)和[文件组织](standards/file-organization.md) |
| 表单、异步反馈、键盘或焦点 | [UI 状态与可访问性](standards/accessibility-and-ui-states.md) |
| 选型、Provider、路由、认证或模块依赖 | [技术基线](architecture/technology-options.md) |
| 样式入口、主题、字体或多语言 | [主题与国际化](guides/theming-and-i18n.md) |
| 环境变量、代理或构建 | [Vite 配置](guides/runtime-config-and-vite.md) |
| 仅文档 | [公共验证范围](../common/README.md#验证范围) |
