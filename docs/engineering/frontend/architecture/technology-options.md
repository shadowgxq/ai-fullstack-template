# Web 前端技术基线

依赖版本见 [package.json](../../../../frontend/package.json) 和 [pnpm-lock.yaml](../../../../frontend/pnpm-lock.yaml)。业务范围以[产品需求](../../../product/README.md)为准。

## 技术选型

| 领域 | 当前实现 |
|---|---|
| 构建 | React 18、TypeScript 5、Vite 6、pnpm。Node ≥20.19，CI 和 Docker 使用 Node 22 |
| 应用装配 | [AppProviders](../../../../frontend/src/app/providers/AppProviders.tsx) 提供 i18next 和 QueryClient，初始化主题、语言及可选埋点，启动时复核已有会话 |
| 状态与请求 | TanStack Query 5、Zustand 和 Axios，分工见[请求与缓存](../standards/react-patterns.md#请求与缓存) |
| 样式与组件 | Tailwind CSS 4、CSS 变量、shadcn/Radix、cva、`cn`、Lucide。日期选择用 React DayPicker 和 date-fns |
| 主题与语言 | Signal Teal 明暗主题，i18next 与 react-i18next 读取内置资源，见[主题与国际化](../guides/theming-and-i18n.md) |
| 动效与导出 | GSAP 处理页面入场，分享时按需加载 html-to-image |
| 测试 | Vitest、Testing Library、jsdom 和 [setupTests.ts](../../../../frontend/src/shared/testing/setupTests.ts) |

## 当前目录与职责

| 目录 | 职责 |
|---|---|
| [app/](../../../../frontend/src/app/) | App、Provider、Router 与全局错误处理 |
| [pages/](../../../../frontend/src/pages/) | 首页、主题、组件目录与详情、登录入口 |
| [widgets/](../../../../frontend/src/widgets/) | 顶栏、全局导航和应用外壳 |
| [features/](../../../../frontend/src/features/) | 认证和分享的界面、状态与外部调用 |
| [shared/](../../../../frontend/src/shared/) | 无业务依赖的 UI、请求、配置、主题、语言、图标、动效和测试工具，另含设备标识、可选翻译与埋点 |

基础展示页、通用账号 UI 和分享属于模板。业务实体、导航、报告和 Agent 工作流按实际需求增加。认证与后端已有对接，AI 服务的[当前链路](../../../architecture/README.md#当前链路)单独验证。

## 依赖方向

`app → pages → widgets → features → entities（按需）→ shared`。上层可直接使用更低层。同层模块默认独立，需要组合时上移。稳定领域对象出现后再引入 `entities`。跨模块按[公开出口](../standards/file-organization.md#模块出口)导入，禁止反向依赖或直接引用其他服务的 Python 源码。

[认证适配器](../../../../frontend/src/features/auth/model/auth.api.ts)处理后端 `code=0` 的成功响应，将 DTO 转成 `AuthUser`。权限来自[提供方契约](../../../contracts/README.md)，缺少管理员字段时禁止按用户名推断。演示入口与实际能力见[组件清单](../components/component-inventory.md#归属与复用边界)。

## 路由与宿主

React Router 6 使用 `createBrowserRouter`。[路由表](../../../../frontend/src/app/router/routes.tsx)同步导入页面。[`/login`](../../../../frontend/src/pages/login/LoginPage.tsx) 兼容外部链接与旧书签，重定向首页，仅在未登录时打开 LoginModal。

页面自行组合 AppShell 和内容容器，Router 不再套一层外壳。项目没有统一的 `.page-container`。[AppHeader](../../../../frontend/src/widgets/app-header/AppHeader.tsx) 的桌面高度由 `h-[60px]` 和 `min-h-[60px]` 定义，窄屏按源码自适应。核对[页面布局](../../../../frontend/design/ui-spec.md#布局与宿主)时排除浏览器与系统界面。
