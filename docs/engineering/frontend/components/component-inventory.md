# Web 组件清单

从下表定位实现和调用边界。props 与导出以源码为准，复用决策见[组件治理](components.md)。所有源码路径相对 `frontend/src/`。

## 工程入口与可见性

| 组件与入口 | 组件负责 | 调用方负责 |
|---|---|---|
| [Button](../../../../frontend/src/shared/ui/button.tsx) | 变体、尺寸、禁用、加载和 `asChild` | 提交保护、动作结果与业务幂等 |
| [Input](../../../../frontend/src/shared/ui/input.tsx)、[Label](../../../../frontend/src/shared/ui/label.tsx)、[Textarea](../../../../frontend/src/shared/ui/textarea.tsx) | 原生字段、标签及只读、禁用、错误样式。Input 无视觉尺寸变体 | 字段关联、校验、辅助说明、计数和自动增高 |
| [Select](../../../../frontend/src/shared/ui/select.tsx) | 单选、键盘、选中指示及展开面板，触发框展示标签 | 选项、分组、图标和禁用条件。搜索或多选需另核对实现 |
| [Switch](../../../../frontend/src/shared/ui/switch.tsx)、[Tabs](../../../../frontend/src/shared/ui/tabs.tsx) | 选中、禁用和键盘交互。Tabs 触发项沿用列表变体 | 开关含义、选项、内容和路由 |
| [Dialog](../../../../frontend/src/shared/ui/dialog.tsx) | Portal、遮罩、焦点、关闭、尺寸及 Header、Body、Footer | 标题、内容、提交与错误恢复 |
| [DropdownMenu](../../../../frontend/src/shared/ui/dropdown-menu.tsx)、[Popover](../../../../frontend/src/shared/ui/popover.tsx)、[Tooltip](../../../../frontend/src/shared/ui/tooltip.tsx) | 触发、浮层、焦点与关闭 | 菜单动作、业务权限和提示内容 |
| [Skeleton](../../../../frontend/src/shared/ui/skeleton.tsx) | 基础占位形状 | 头像、文字和内容区的实际排布 |
| [Calendar](../../../../frontend/src/shared/ui/calendar.tsx) | DayPicker 包装 | 月份、日期选择、禁用规则和 locale |
| [QueryComposer](../../../../frontend/src/shared/ui/QueryComposer/index.ts) | 输入、键盘、候选与搜索状态。模式见[类型定义](../../../../frontend/src/shared/ui/QueryComposer/query-composer.types.ts) | 提供查询适配、候选渲染、文案和提交回调，解释结果 |
| [ShareDialog](../../../../frontend/src/features/share/index.ts) | share 的 model 管动作和文案，adapter 调浏览器 API，UI 管预览、菜单与恢复 | 提供分享内容和海报 |
| [AuthField、AuthForm、LoginModal、ChangePasswordForm、ChangePasswordModal](../../../../frontend/src/features/auth/index.ts) | auth 管字段、认证状态和流程 | 通过 feature 出口使用，禁止跨模块导入内部的 GoogleLoginButton |
| [AppHeader](../../../../frontend/src/widgets/app-header/index.ts) | 导航、设置和账户，SettingsMenu 与 AccountMenu 保持内部可见 | 通过应用外壳装配 |
| [AppShell、AppFooter](../../../../frontend/src/widgets/app-shell/index.ts) | 顶栏、主内容跳转、页脚策略、认证浮层和页面动效 | 页面提供主内容和布局，沿用现有 Provider |

## 归属与复用边界

- [组件目录](../../../../frontend/src/pages/components/componentCatalog.ts)负责组织[演示和详情页](../../../../frontend/src/pages/components/)。展示分类、模块公开出口和设计库位置都不能单独判定[公共层归属](components.md#公共层准入)。
- [认证能力开关](../../../../frontend/src/features/auth/model/auth.capabilities.ts)区分真实接口和开发演示。默认使用用户名密码注册、登录、会话重验与退出。邮箱验证码、Google、找回和修改密码只在显式演示模式下开放。设计稿中的认证示例不改变[后端契约](../../../contracts/README.md)。
- 现有 QueryComposer 支持 `remote_only`、`natural_language_only`、`hybrid`。Calendar 和 QueryComposer 继续复用 shared 实现，认证和分享留在各自的 feature。
- Card、ListItem、Feedback 以及 Label、Input 与说明的组合按实际场景维护。展示示例不会自动产生同名公共 API。链接、认证文字按钮和 Tabs 的视觉差异见 [Token 政策](../../../../frontend/design/tokens.md#组件状态与运行适配)。

## Pencil 定位与映射

用[资产登记](../../../../frontend/design/README.md#资产登记)找到 [core.lib.pen](../../../../frontend/design/core.lib.pen)。下表把展示板与具体组件或状态分开。使用前在设计工具中核对当前节点、主题、实例覆盖、命名空间和导入关系。

| 设计内容 | 展示板 | 主组件或状态 |
|---|---|---|
| Foundations、Semantic colors、Typography and spacing | `MKpT9`、`KNJdR`、`lhFZv` | 明暗概览、颜色配对、文字角色、间距与焦点参数 |
| Button | `et1HX` | default `j8DiT`、outline `EthvI`、secondary `xWh1X`、ghost `YIss5`、destructive `y6hYPZ`、link `hrEJg` |
| Input、Label、Textarea | `HVHuZ`、`zhytp`、`tv1M5` | 控件本体依次为 `mTBzU`、`QS5ir`、`v1JdnQ` |
| Select | `C0zvOR` | 默认 `MCyOS`，展开 `wl5iK` |
| Tabs | `U3VfEB` | segmented `m1mgV8`，underline `O51Bi` |
| Switch | `WUSkr` | on `FdzMi`、off `BHVZs`、disabled `I8Ezw` |
| Dialog、DropdownMenu | `KJiwo`、`zIN7D` | 基础弹窗 `ocBvt`，菜单展开 `AwJuH` |
| Popover、Tooltip | `RQqGP`、`m8XoV8` | 默认 `YgyA1`、紧凑 `bPBFx`、提示可见 `U6Q5Go` |
| Skeleton | `S87yt` | 基础形状 `Q4c4tU` |
| Authentication modes | `bzlJA` | 邮箱验证码 `umFLL`，邮箱注册 `QXQie` |
| ShareDialog | `PsC2d` | `HrXnd`，分享预览、图片生成、菜单和恢复 |
| QueryComposer | `lBtrf` | `w6TU7`，候选、自由输入、加载、无结果、重试、多行和禁用 |

当前公共库没有独立的默认密码登录、认证字段、Calendar、AppHeader、AppShell 或目录与详情页主稿。页面宽度按[布局与宿主](../../../../frontend/design/ui-spec.md#布局与宿主)核对，当前未提供手机稿。设计定位和运行验收分开记录。
