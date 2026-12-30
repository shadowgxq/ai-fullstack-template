# Web 组件 API

[组件治理](../components/components.md)决定是否新增和放在哪一层。本页规定组件对调用方暴露的接口。

## 属性与事件

- 默认用函数组件，类型命名为 `ComponentNameProps`。事件用 `onXxx`，内部处理函数用 `handleXxx`。
- 自定义布尔属性遵循[公共命名](../../common/code-quality.md#变量与函数)。继承 DOM、Radix 或 DayPicker 时保留 `disabled`、`open`、`checked` 等原名。
- 互斥变体使用 `variant`、`size`、`tone` 等有明确取值的属性。用命名 union 表示选项，从同一类型来源派生标签和样式映射。
- 复杂内容优先使用 `children`、具名子组件或 render prop。可复用组件把 `className` 传给根元素，需要访问 DOM 时按场景透传 ref。
- 受控模式用 `value/onChange` 等成对接口，非受控模式用 `defaultValue` 等初值。避免同时维护两份可写状态。

## 交互与数据

组件接收展示所需的数据和事件。共享控件负责焦点、键盘和状态呈现。提交、导航、提示文案和结果解释留给调用它的功能模块。

例如，表单将 mutation 状态映射到 [Button](../../../../frontend/src/shared/ui/button.tsx) 的 `loading`，统一由 [`onSubmit`](react-patterns.md#交互边界)检查能否提交。其他控件按实际导出传参，不假定都接受 `loading` 或 `isPending`。字段错误、焦点恢复和不可用状态见 [UI 状态](accessibility-and-ui-states.md)。

## 样式与组合

- 颜色、间距、圆角和字体遵循 [Token 政策](../../../../frontend/design/tokens.md)。状态样式优先使用 `data-state`、`aria-invalid` 和 `disabled`，接线见[主题指南](../guides/theming-and-i18n.md)。
- 局部类名表达结构，如 `.root`、`.header`、`.content` 和 `.action`。组件控制内部间距，外部布局和间距由调用方控制。
- 图标、输入框和操作组合成一个输入控件时，共用外框与焦点反馈。内部按钮保留独立的可访问名称和键盘操作。普通字段沿用原控件的默认样式。
