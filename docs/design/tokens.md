# 共享配色政策

## 唯一值源

Web 和微信小程序共用的 Light / Dark 品牌色与状态色取自 [global.css](../../frontend/src/shared/styles/global.css)。小程序通过 [sync-tokens.mjs](../../miniprogram/scripts/sync-tokens.mjs) 按白名单生成本端色板、原生主题和图标，运行时无需加载 Web CSS。

字体、尺寸、布局和组件由各端独立维护。Web 的语义映射见 [Web Token](../../frontend/design/tokens.md)。小程序的三层别名与原生主题映射见[移动 Token](../../miniprogram/design/tokens.md)，尺寸定义见 [tokens.scss](../../miniprogram/src/shared/styles/tokens.scss)。

## 变更边界

修改共享色值时，先在 Web 源文件变更，再同步小程序生成物。核对两端直接消费者、深浅主题和对应设计表达。目录迁移应保留生成方向和依赖，避免另建手写色值表。只改本端尺寸、交互或布局时，检查范围限于受影响的客户端。
