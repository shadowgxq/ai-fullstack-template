# 微信小程序技术基线

## 当前实现

| 领域 | 选择与约束 |
|---|---|
| 平台 | Taro 4.3.0、React 18.3.1、TypeScript。只生成微信小程序，沿用原生页面、导航和 TabBar |
| 环境 | Node 22、pnpm 10.33.0，使用本地 CLI、独立 [package.json](../../../../miniprogram/package.json) 和 [pnpm-lock.yaml](../../../../miniprogram/pnpm-lock.yaml) |
| 构建 | [Webpack 5 配置](../../../../miniprogram/config/index.ts)关闭依赖预打包，保留源码 Watch。开发和生产编译前生成类型、主题和图标 |
| 样式 | Sass 与 CSS Modules，以 375 逻辑 px 为基准，关闭自动 pxtransform，宽度由流式布局适配 |
| 状态与网络 | React 保存局部状态，Zustand 维护外观偏好，TanStack Query 管远端数据。请求使用 `Taro.request` 与运行时解析 |
| 契约与主题 | [后端 OpenAPI](../../../contracts/README.md#小程序消费者)生成端内类型。[共享配色](../../../design/tokens.md)生成 Reference 颜色，尺寸、语义和组件别名归[移动 Token](../../../../miniprogram/design/tokens.md) |

框架组合参考 [Taro 4.3.0 模板](https://github.com/NervJS/taro/tree/v4.3.0/packages/taro-cli/templates/default)。Taro 包保持同版本，Webpack 按 [runner 的 peer 依赖](https://github.com/NervJS/taro/blob/v4.3.0/packages/taro-webpack5-runner/package.json)精确锁定 `5.91.0`，不使用 `^` 范围。升级时一起核对依赖、锁文件和[微信生产产物](../guides/runtime-and-verification.md#验证范围)。

## 代码边界

[`app.tsx`](../../../../miniprogram/src/app.tsx) 装配 Provider 和宿主监听，[`app.config.ts`](../../../../miniprogram/src/app.config.ts) 注册页面与 Tab。`pages` 可以使用 `features` 和 `shared`。`features` 可以使用 `shared`，不能导入 `pages`。`shared` 内的请求、平台适配和组件都不能反向依赖 `features` 或 `pages`。各层均不导入 Web 源码。

| `src/` 下的目录 | 负责 |
|---|---|
| [pages/](../../../../miniprogram/src/pages/) | 原生页面入口、布局与交互组合 |
| [features/](../../../../miniprogram/src/features/) | 认证规则、组件目录和演示交互，按真实职责扩展 |
| [shared/api/](../../../../miniprogram/src/shared/api/) | 请求、错误、会话、生成类型和 gateway |
| [shared/platform/](../../../../miniprogram/src/shared/platform/) | 微信能力与宿主兼容，包括缺少 AbortController 或 AbortSignal 时的补充实现 |
| [shared/query/](../../../../miniprogram/src/shared/query/) | QueryClient 和非浏览器生命周期 |
| [shared/theme/](../../../../miniprogram/src/shared/theme/)、[shared/styles/](../../../../miniprogram/src/shared/styles/) | 主题偏好、原生栏同步、生成色板与本端 Token |
| [shared/ui/](../../../../miniprogram/src/shared/ui/) | [本端基础控件](../components/component-inventory.md) |

## 当前与扩展

模板支持用户名密码登录、账户查询与退出、外观切换和本地组件演示。选图与上传已有客户端适配函数。微信身份交换、账户绑定、支付、订阅通知、生产媒体存储和真实 AI 页面尚未接入，不能展示为已完成业务。

当前使用原生导航和 TabBar。底部弹层、侧滑与拖动排序只在演示功能中实现。自定义导航、通用固定操作栏、虚拟列表或分包按实际业务与包体需要评估，再补宿主、状态和性能验证。
