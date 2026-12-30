# 小程序组件清单

## 公共组件

以 [shared/ui/index.tsx](../../../../miniprogram/src/shared/ui/index.tsx) 的导出与类型为准，样式见 [ui.module.scss](../../../../miniprogram/src/shared/ui/ui.module.scss)。

| 组件 | 使用边界 |
|---|---|
| PageShell | 提供主题根、流式内容宽度、原生主题同步和安全区。Tab 页声明 `withTabBar`，避免重复预留底部空间 |
| Button | 主操作、次操作和危险操作。提供按下、加载、禁用与最小触控尺寸，不预设支付或分享能力 |
| Field | 受控的原生 Input，带可见 Label、焦点、错误和键盘避让。调用方负责校验 |
| Card、Stack | 表面与纵向排列，内容自然撑高，不持有业务状态 |
| Title、Body | 标题、正文与辅助层级，允许自然换行 |
| Notice | 中性、错误或成功反馈。成功文案须有真实的操作结果 |
| StatePanel | 内容级加载、空态和错误，支持静态骨架和可选重试。其他可用区域保持可操作 |

## 功能内组合

[组件目录](../../../../miniprogram/src/features/component-library/catalog.ts)与[演示页](../../../../miniprogram/src/pages/demo/index.tsx)提供本地交互。Cell、Search、Tabs、Switch、Checkbox、Radio、Badge 等按当前页面或功能组合，不能从设计名称推断 shared 导出。

| 场景 | 源码与边界 |
|---|---|
| 原生对话框、动作面板和底部弹层 | [overlays-demo.tsx](../../../../miniprogram/src/features/component-library/overlays-demo.tsx) 将筛选草稿与已应用条件分开，确认后才更新列表 |
| 多行侧滑 | [页面配置](../../../../miniprogram/src/pages/demo/index.config.ts)注册[原生侧滑组件](../../../../miniprogram/src/features/component-library/native/swipe-cell/)。触点移动由原生组件处理，React 接收开始与开合事件。分发保留许可 |
| 拖动排序 | [reorder-demo.tsx](../../../../miniprogram/src/features/component-library/reorder-demo.tsx)合并移动更新，松手结算顺序，支持取消与重置 |

示例中的收藏、删除和排序只改变页面状态。目录数量、最近使用与统计是静态样例，未接服务的入口只给说明。具体导航见[小程序 README](../../../../miniprogram/README.md#后端连接)。

## 新增与设计映射

优先组合现有控件。新增能力先放到使用它的功能中，出现[稳定的共同职责](../../common/code-quality.md#复用与抽象)再提取。保留仍受支持的模板控件。复杂日期或选择器按真实需求核对官方或第三方实现的版本、主题与平台兼容性。

使用 [mobile.lib.pen](../../../../miniprogram/design/mobile.lib.pen) 和[移动设计交接](../../../../miniprogram/design/design-handoff.md#页面引用与主组件来源)定位主组件与实例。Web 的 `core.lib.pen`、Calendar、QueryComposer 和分享流程不自动进入小程序。页面图标和原生 TabBar 共用本地 Lucide 形状与生成配色，见[移动 Token](../../../../miniprogram/design/tokens.md)。
