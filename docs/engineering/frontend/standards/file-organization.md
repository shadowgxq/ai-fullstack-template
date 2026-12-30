# Web 文件组织与模块出口

按[分层职责](../architecture/technology-options.md#当前目录与职责)确定位置，再按用途选文件名。少量私有类型与逻辑先就近保留，避免预建空目录。

## 文件命名

| 类别 | 命名 |
|---|---|
| 模块目录、组件实现、局部样式 | `kebab-case/`、`ComponentName.tsx`、`ComponentName.module.css` |
| Hook 与 store | `useXxx.ts`、`*.store.ts` |
| API 和请求 Hook | `*.api.ts`、`*.queries.ts`、`*.mutations.ts` |
| 类型、常量与工具 | `*.types.ts`、`*.constants.ts`、`*.utils.ts` |
| 测试 | `*.test.ts` 或 `*.test.tsx`，与被测文件相邻 |

枚举值、选项和 label、tone、icon 映射放在负责该语义的模块中。union 可从同一来源就近导出。业务常量不放 `shared/config/`。

## 组件目录

页面私有组件放 `pages/<page>/ui/`，页面区块放 `widgets/<widget>/ui/`，用户动作放 `features/<feature>/ui/`，领域对象展示按需放 `entities/<entity>/ui/`。只有通过[公共层准入](../components/components.md#公共层准入)的控件才进入 `shared/ui/`。

新建命名组合组件采用 `ComponentName/ComponentName.tsx`，同目录用 `index.ts` 导出，按需添加局部样式。不在 `index.tsx` 写组件实现。shadcn primitive 保留 `shared/ui/button.tsx` 这类平铺文件。

App、Provider、Router 和路由页面入口保留在模块根目录。现有 AppHeader、AccountMenu、SettingsMenu、AppFooter 以及 `pages/components/componentCatalog.ts` 沿用当前结构，无需为目录对称搬迁。

## 模块出口

- 对外通过 feature、widget 或组合组件的 `index.ts` 明确列出 named export。出口不写实现，避免 `export *`。同模块内部用相对路径，不从自己的出口回流导入。
- 跨模块不得绕过出口读取对方的 `api/`、`model/` 或 `ui/`。例如从 `@/features/auth` 取 LoginModal，从 `@/shared/ui/QueryComposer` 取 QueryComposer。
- primitive 按文件导入，如 `@/shared/ui/button`。[shared/ui/index.ts](../../../../frontend/src/shared/ui/index.ts) 保持空出口。编辑器、图表和导出能力保留独立入口，按需加载。

## Hook、逻辑与测试

- 组件私有 Hook 跟随组件。多个组件共用时放所属模块的 `model/`，与 query key、请求 Hook 和 selector 一起维护。
- 防抖、快捷键和全局监听先就近实现。确认有至少两个稳定的无业务场景，再考虑放 `shared/hooks/`。公共 Hook 不依赖业务 API、store、路由或文案。
- 无业务的纯函数放 `shared/utils/`。防抖、节流或幂等逻辑若涉及特定业务规则，留在对应模块。
- DTO 转换、未知值、选项映射和提交保护在实现旁测试。`shared/testing/` 只放跨模块测试工具，业务 fixture 留在所属模块。
