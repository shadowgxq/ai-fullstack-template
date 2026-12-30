# 微信小程序开发规范

## 页面与生命周期

页面用 `@tarojs/components` 的 View、Text、Button、Input、Image 和[本端控件](../components/component-inventory.md)。不引入 HTML、DOM API、localStorage、浏览器 fetch、React Router 或 Web UI。[ESLint](../../../../miniprogram/eslint.config.mjs) 覆盖部分跨平台误用。微信能力通过宿主适配调用，页面不直连数据库或 AI 服务。

- 每页在[注册表](../../../../miniprogram/src/app.config.ts)维护一个路径。普通页面使用 `navigateTo` 和 `navigateBack`，保留原生返回栈。Tab 用 `switchTab`。例如[组件库导航](../../../../miniprogram/src/features/component-library/navigation.ts)先保存搜索词，目标页显示时取用一次，跳转失败即清除。
- 页面隐藏后可能仍挂载。需要返回刷新时用 `useDidShow`，后台暂停用 `useDidHide`。局部交互留在组件中，跨页客户端偏好用 Zustand，远端状态交给 Query。
- [App](../../../../miniprogram/src/app.tsx) 用 show 和 hide 同步 `focusManager`，集中安装并成对移除网络与主题监听。[网络适配](../../../../miniprogram/src/shared/query/lifecycle.ts)用 `onlineManager` 更新在线状态。新事件优先于迟到的初始快照，读取失败不推断为离线。管理器接口参考 [TanStack 非浏览器生命周期](https://tanstack.com/query/latest/docs/framework/react/react-native)，宿主事件以微信实现为准。

## 请求与会话

| 边界 | 实现与失败处理 |
|---|---|
| [构建配置](../../../../miniprogram/config/env.ts) | `TARO_APP_API_BASE_URL` 只填不带凭证和路径的 origin。生产联网必须使用 HTTPS。空值允许离线预览，网络操作报告未配置 |
| [请求层](../../../../miniprogram/src/shared/api/request.ts) | 只接受以单个 `/` 开头的站内路径。受保护请求向可信后端发送 Bearer。超时 15 秒，取消时中止 RequestTask、忽略迟到回调。Taro 同时返回 Promise 和回调时，外层归一化错误后还要处理内部拒绝 |
| [Gateway](../../../../miniprogram/src/shared/api/gateway.ts) | 登录和 `/health` 不带当前 token。类型来自[后端契约](../../../contracts/README.md#小程序消费者)，响应仍需运行时解析。区分取消、网络、HTTP、业务和解析错误 |
| [QueryClient](../../../../miniprogram/src/shared/query/client.ts) | 读取仅对网络错误或 HTTP 5xx 自动重试一次，写操作不自动重试。维护单一重试入口，不持久化用户查询缓存 |
| [会话存储](../../../../miniprogram/src/shared/api/auth-token.ts) | token 写入成功后才切换内存身份。登录成功和清理会话时清除旧缓存。退出失败不能声称后端已撤销凭证 |

[登录提示](../../../../miniprogram/src/features/auth/login-error.ts)按[认证契约](../../../contracts/README.md#认证与字段错误)区分凭证错误和暂时锁定。登录请求不带 token，失败时保留已有会话。

受保护请求返回 `401` 时，只有发起请求时携带的 token 仍是当前 token，才清除会话。迟到的 `401` 不能清除新登录。`503` 保留会话。本地清理失败时保留原始 HTTP 错误。回归用例见 [api.test.ts](../../../../miniprogram/tests/api.test.ts)。

## 微信身份与媒体

[微信适配器](../../../../miniprogram/src/shared/platform/wechat.ts)只负责宿主调用。本地存储不能保证凭证保密。token、密码、一次性 code 和用户图片路径不得写入日志或作为文案展示。

- `requestWeChatLoginCode()` 只获取一次性 code，交给可信后端交换。客户端不持有 AppSecret。
- `chooseImage()` 由用户操作触发。取消返回 `null`，拒绝授权或读取失败时提供可恢复的错误。选中后先得到本地路径。
- `uploadImage()` 要求 HTTPS，分别检查 HTTP 状态和 JSON。业务层提供可信地址、字段与凭据，继续解析业务结果。禁止向任意第三方附带本站 Bearer。接入时核对合法域名、隐私声明、文件大小、类型、内容和资源授权。

## 样式与反馈

组件用 CSS Modules，原生 page 和主题根类集中在 `app.scss` 与[移动 Token](../../../../miniprogram/design/tokens.md)。行内样式只处理运行时测量，设备返回的 px 不再转换为 rpx。不要为复用 Web 类名引入 Tailwind 适配。

字段有独立标签，提示文字不能代替标签。按微信实际能力处理焦点和辅助功能。等待和禁用时阻止重复操作，失败后保留输入并给出恢复方式。长文本自然换行，不为容纳文案缩小触控区域。
