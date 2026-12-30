# Web 主题与国际化

Signal Teal 使用 light 和 dark 两套配色，共用几何参数。视觉选择见 [UI 规范](../../../../frontend/design/ui-spec.md)，变量和设计同步见 [Token 政策](../../../../frontend/design/tokens.md)。

## 样式与字体

- [global.css](../../../../frontend/src/shared/styles/global.css) 集中维护 Tailwind CSS 4 入口、主题值、`@theme inline` 和 reset。reset 放入 `@layer base`，避免覆盖 utilities。
- 语义变量 `--foreground`、`--primary` 对应 `text-foreground`、`bg-primary`，CSS Modules 使用同一组变量。业务组件不按 mode 硬编码颜色。
- 条件类使用 [`cn`](../../../../frontend/src/shared/utils/cn.ts)。shadcn CLI 沿用 [components.json](../../../../frontend/components.json) 的别名和样式入口，避免另建 `components/ui` 或 `lib/utils`。
- [index.html](../../../../frontend/index.html) 通过 Google Fonts 加载 Inter、Noto Sans SC 和 IBM Plex Mono，保留 sans、mono 与系统字体回退。离线部署需单独处理 `fonts.googleapis.com` 和 `fonts.gstatic.com`，排查外连时区分字体、业务与埋点请求。

## 主题接线

1. 首帧脚本在 React 加载前设置 `<html data-theme>`。首次使用系统明暗偏好，存储不可读、损坏或 mode 非法时仍可启动。
2. [theme-store.ts](../../../../frontend/src/shared/theme/theme-store.ts) 使用 Zustand 的 `ui-theme` 保存 mode，读取旧偏好时保留有效 mode，忽略旧 preset。
3. [ThemeInitializer](../../../../frontend/src/app/providers/ThemeInitializer.tsx) 同步根元素属性。主题页和设置菜单通过 [`useTheme()`](../../../../frontend/src/shared/theme/useTheme.ts) 读取 `mode`、`setMode` 和 `toggle`。

修改默认值或存储格式时同时检查首帧脚本与 store，避免刷新后主题闪烁。

## 国际化接线

[instance.ts](../../../../frontend/src/shared/i18n/instance.ts) 加载 [en 和 zh 资源](../../../../frontend/src/shared/i18n/locales/)，默认 `en`。[locale-store.ts](../../../../frontend/src/shared/i18n/locale-store.ts) 用 `ui-locale` 保存偏好，`setLocale` 同步 i18next。[LocaleInitializer](../../../../frontend/src/app/providers/LocaleInitializer.tsx) 更新文档语言、标题与描述。

界面用 `useTranslation().t()` 取文案，设置菜单用 `useLocale()` 切换语言。新增文案补齐各语言同名 key。技术标识符、组件名和调用方提供的内容按实际需要处理。内置 i18n 无需访问[远端翻译服务](runtime-config-and-vite.md#浏览器配置)。

新增语言时同步资源、`SUPPORTED_LOCALES`、输入校验、SettingsMenu 选项、文档 `lang` 映射和测试。

## 移除或替换

默认保留主题和国际化。明确变更项目基线时，先核对 AppShell、主题页、组件示例和错误页的消费者，再同步 store、Provider、首帧脚本、资源、依赖、测试和文档。删除演示页不连带移除公共能力。
