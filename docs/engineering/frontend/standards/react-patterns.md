# React 状态、请求与性能

适用于本端 React 18、Vite 和 TanStack Query 5。参考 [Vercel React Best Practices](https://github.com/vercel-labs/agent-skills/blob/main/skills/react-best-practices/SKILL.md) 时，按[现有技术基线](../architecture/technology-options.md)选择适用规则。Next.js、RSC 和更新版本专用 API 不在当前范围。

## 状态与 Effect

| 数据 | 维护位置 |
|---|---|
| 远端数据、请求状态和缓存 | TanStack Query，请求 Hook 放在相应 feature 或 entity 的 model |
| 可分享或返回后恢复的筛选、分页和 Tab | URL，明确解析失败、缺省与历史导航行为 |
| 草稿与短暂交互 | 组件本地维护。多个组件共同修改时上移到最近公共拥有者 |
| 跨组件客户端状态 | 现有 store。只订阅需要的字段，避免复制 query 结果 |

- render 保持纯净，不发请求、写 store、改 DOM 或创建订阅和计时器。组件类型定义在渲染函数外。只提升真正静态的值，依赖用户、语言或主题的值按当前上下文计算。
- 派生值直接计算。草稿明确初值和重置条件，避免用 Effect 跟随 props 或 query 反复覆盖用户输入。更新依赖旧状态时用函数式写法，不原地修改 props、state 或缓存数组。
- Hook 只在组件或自定义 Hook 顶层调用。自定义 Hook 用 `use` 加用途命名，纯函数不加 `use`。共享 Hook 复用逻辑，各次调用仍有独立状态。
- 用户触发的动作留在事件处理函数中。Effect 用于同步外部系统，声明完整依赖，清理监听、订阅和计时器。不要用 ref 跳过 StrictMode 暴露的清理问题，影响显示的数据放入状态。
- 仅在回调中读取的值无需额外建立渲染订阅。选择状态位置可参考 [React 状态共享](https://react.dev/learn/sharing-state-between-components)、[Effect 使用条件](https://react.dev/learn/you-might-not-need-an-effect)和 [Hook 复用](https://react.dev/learn/reusing-logic-with-custom-hooks)。

## 请求与缓存

复用[共享请求客户端](../../../../frontend/src/shared/api/)和 QueryClient。query key 覆盖影响结果的参数与用户或 scope。身份切换时隔离或清除旧缓存。mutation 成功后明确更新或失效相关数据，避免只修改当前页面。

独立请求并行，有前置依赖时再串行。必须全部成功才有意义时可用 `Promise.all`。允许局部成功时独立查询或显式聚合，保留其他区域已取得的数据。

搜索和参数切换向下传递 `AbortSignal`，并检查返回值是否仍对应当前输入。即使适配器忽略取消，迟到结果也不能覆盖新内容。QueryComposer 通过公开搜索接口扩展，可查阅[内部实现](../../../../frontend/src/shared/ui/QueryComposer/useQueryComposerSearch.ts)，不可跨模块直接导入该 Hook。

缓存与取消行为对照锁定版本的 [Query Keys](https://tanstack.com/query/latest/docs/framework/react/guides/query-keys) 和 [Query Cancellation](https://tanstack.com/query/latest/docs/framework/react/guides/query-cancellation) 核实。

## 交互边界

表单的 `onSubmit` 或统一 action 同时保护按钮、Enter 和快捷键。等待期间阻止重复提交，失败时保留输入，区分取消与失败。控件禁用只覆盖界面，服务端仍需维护幂等。

防抖或节流用于搜索、resize 和 scroll 等高频事件，明确等待时间、首次和末次触发及取消方式。Effect 清理时取消待执行回调。全局监听避免逐实例注册，只有无需 `preventDefault` 时使用 passive。

## 性能顺序与模块边界

1. 先查重复请求、串行等待和首屏大依赖。重型图表、编辑器或图片导出按需使用动态 `import()` 或 `React.lazy` 与 Suspense，提供加载和失败处理。保留[模块公开出口](file-organization.md#模块出口)，不访问第三方私有路径。
2. 依据 Profiler 处理昂贵渲染。`useMemo`、`useCallback` 或 `memo` 需要可验证的收益。输入不流畅再评估 `useDeferredValue` 或 transition，它们不会减少网络请求。
3. 列表使用稳定业务 key。确认瓶颈后再虚拟化，并核对键盘与滚动恢复。用同环境的前后数据验证改动。
