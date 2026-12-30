# 微信小程序运行与验收

开发环境和命令见[小程序 README](../../../../miniprogram/README.md)。使用支持目标基础库的稳定版微信开发者工具，本端接入基线为 3.0.0 及以上。仅在明确要求时打开相应工具或操作设备。

## 验证范围

按[公共验证范围](../../common/README.md#验证范围)选择与改动相关的检查。仅修改文档时检查 diff、链接和直接引用。

| 改动 | 定向检查 | 仍需独立确认 |
|---|---|---|
| 请求、会话与存储 | 类型、Lint、[API 用例](../../../../miniprogram/tests/api.test.ts)和[平台用例](../../../../miniprogram/tests/platform.test.ts) | 真实后端联通与微信授权 |
| 主题、Token 或图标 | [双主题生成](../../../../miniprogram/tests/tokens.test.ts)、[原生栏](../../../../miniprogram/tests/native-theme.test.ts)、[Tab 图标](../../../../miniprogram/tests/tab-icons.test.ts)及生成物漂移 | 设备上的颜色、对比度与文字可读性 |
| 手势和弹层 | [组件交互](../../../../miniprogram/tests/component-interactions.test.ts)、[侧滑](../../../../miniprogram/tests/native-swipe-cell.test.ts)和[触点更新](../../../../miniprogram/tests/gesture-frame.test.ts) | 触摸、滚动冲突、键盘和返回行为 |
| 配置、依赖或组件 | 相关静态检查与测试，获授权后执行微信生产构建和 [`check:dist`](../../../../miniprogram/scripts/check-dist.mjs) | 原生 API、导航和真机体验 |
| 新业务关键流程 | 提供方契约、直接消费者及验收要求中的真实服务调用 | 未覆盖的平台、权限与发布状态 |

[Vitest 配置](../../../../miniprogram/vitest.config.ts)只在测试中将 Taro 映射到 [mock](../../../../miniprogram/tests/taro-mock.ts)。[小程序 CI](../../../../.github/workflows/miniprogram.yml) 独立检查产物，包括页面文件、导航、主题图标、样式、原生侧滑组件及许可。编译不会上传或提审。

## 首次人工运行

1. **页面与返回。** 首次编译完成后导入 `miniprogram/`，由 [project.config.json](../../../../miniprogram/project.config.json) 指向 `dist/`。逐项对照 [`pages` 与 `tabBar.list`](../../../../miniprogram/src/app.config.ts)，检查 Tab 切换、二级页面返回、登录后的来源页与无返回栈时的去向。
2. **布局与主题。** 以 375 逻辑 px 检查代表页面。布局变化时补 320、430 及较宽窗口，PC 微信核对居中与限宽。检查切换主题、返回保留页面、长文本、正常内容、加载、空态和失败。避免重复绘制原生导航与胶囊，Tab 页不重复留底，其他页面保留安全区。
3. **交互与授权。** 检查键盘开合时最后字段和提交按钮是否可达。改到相关能力时核对底部弹层取消与确认、侧滑关闭、拖动取消、断网恢复，以及选图取消、拒绝授权与本地预览。上传验收需要真实业务端点。
4. **账户联调。** 用专用测试账户验证登录、`me`、退出及旧 token 被拒，区分 `401` 和 `503`。`/health` 只说明服务存活，依赖状态看 `/ready`，认证仍需走完整请求。

按实际环境记录 AppID 是否就绪、合法域名、隐私配置、开发者工具及目标 iOS 和 Android 微信设备的覆盖情况。缺少前提时标明阻塞或未执行的项目，不能把 mock、编译或单个平台的结果外推到其他终端。
