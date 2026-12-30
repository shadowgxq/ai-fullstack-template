# Web 交互状态与可访问性

## 状态与反馈

按产品和契约覆盖实际可达状态。反馈放在用户操作或需要纠正的位置。标题、标签和按钮已说明的操作无需再写一段介绍。保留影响决定的限制、风险、操作后果和恢复方式。

| 状态 | 用户应看到什么 |
|---|---|
| `loading` | 首次加载保留布局，提供可理解的进度或占位 |
| `empty` | 已确认没有内容，说明原因或给出可行的下一步 |
| `error` | 首次加载失败给出具体反馈与恢复入口。提交失败保留输入并恢复操作 |
| `stale` | 保留已有内容并说明时效。刷新失败时说明哪些内容未更新 |
| `pending` | 在触发处显示一次等待反馈，阻止重复操作。长任务只显示真实进度 |
| `success` | 让用户看见结果。页面变化已经说明成功时无需重复提示 |
| `disabled` | 阻止动作，说明不可用原因 |
| `readonly` | 保持内容可见，仅限制编辑 |
| `no access` | 避免显示误导性的可执行入口，按需说明权限限制 |

加载和等待不能只显示转圈图标。按场景使用可见文字、`aria-busy` 或状态区域。影响任务结果的异步变化必要时通过 live region 通知辅助技术。

## 控件与键盘

- 动作用 `button`，导航用 `a`，优先使用原生语义。自定义角色须实现相应的键盘、焦点与状态行为。图标按钮有可访问名称，状态不能只靠颜色表达。
- 非提交按钮显式使用 `type="button"`，提交按钮用 `type="submit"`。点击、Enter 和快捷键走[同一提交入口](react-patterns.md#交互边界)。优先用原生 `disabled`，设 `aria-disabled` 时处理函数也要阻止动作。
- 保留可见键盘焦点，主要路径可完整进入、操作和退出。可点击列表行把横向内边距放在交互元素内。悬停与键盘聚焦的高亮覆盖同一圆角区域，文字和图标不贴边。
- Button 核对默认、悬停、按下、键盘焦点、禁用和加载。Input、Select 按支持的能力区分聚焦、禁用、只读和校验失败。Switch、Tabs 分别检查选中、未选、禁用和键盘焦点。

## 表单与浮层

字段有可识别的标签，必要时补充说明。错误文案在字段附近可见，按需用 `aria-invalid` 和 `aria-describedby` 关联。

菜单、Popover、Select、Tooltip 和 Dialog 优先复用[现有控件](../components/component-inventory.md)。打开时有明确焦点入口，关闭后回到合理触发点。Dialog 有标题，必要时补描述。默认允许 Escape 关闭，必须限制关闭时说明原因并提供退出方式。高度受限时内部滚动，操作始终可达。

## 响应式与动效

- 检查明暗主题、长中英文、内容增长、字体回退、200% 文本缩放和粗指针。按钮和卡片用自然换行与最小高度容纳内容，不按视口宽度直接缩放字号。
- 页面避免横向溢出。宽表在具名、可聚焦的局部容器中滚动。固定格式内容设置稳定尺寸或响应式约束，浮层不能裁掉正文与操作。
- 按 `--control-hit-size` 和真实点击容器核对触控目标。图标和 Switch 轨道的视觉尺寸不能代替命中范围。使用伪元素扩大范围时检查实际命中与相邻目标重叠。
- AppShell 用 [useApplePageMotion](../../../../frontend/src/shared/motion/useApplePageMotion.ts) 在路径变化时处理 `#main-content` 内的 `[data-page-motion]`，没有标记时选择直接子元素。动画不阻塞交互，遵循 `prefers-reduced-motion` 并在卸载时清理。
- 项目按正文和操作文字 4.5:1、必要控件边界和状态 3:1 核对。装饰分隔线不能成为唯一识别依据。设计尺寸、截图和静态 Token 检查不能证明浏览器中的实际表现。

对照 WCAG 的[文字对比](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)、[非文字对比](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)和[目标尺寸](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)时，分别核对项目目标和标准中的适用条件。
