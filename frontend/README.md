# Web 前端

Web 应用由本仓库独立维护。开发任务按[前端工程规范](../docs/engineering/frontend/README.md)选择对应章节，设计稿、视觉规范、Token 和交接说明见 [Web 设计](design/README.md)。

## 安装与检查

需要 Node ≥20.19 和 pnpm 10.33.0。CI 和 Docker 使用 Node 22。

```bash
cd frontend
pnpm install --frozen-lockfile
pnpm dev                       # localhost:5173，默认代理到 http://127.0.0.1:8000
pnpm typecheck
pnpm lint:ci
pnpm test
pnpm format:check
pnpm build
pnpm preview --host 127.0.0.1 --port 4173
```

`pnpm check` 运行本端的类型、Lint、测试和格式检查。`pnpm format` 会改写文件。Vite preview 仅预览静态构建，联调使用 `pnpm dev` 或在仓库根目录运行 [`make up-web`](../README.md#本地启动)。

## 基础能力与集成

[路由表](src/app/router/routes.tsx)包含首页 `/` 和 `/foundation`、主题页 `/theme`、组件目录 `/components`、组件详情 `/components/:componentName`、登录入口 `/login` 和 404 页面。应用外壳、分享和 QueryComposer 见[组件清单](../docs/engineering/frontend/components/component-inventory.md)。切换主题或增加语言时参考[主题与国际化](../docs/engineering/frontend/guides/theming-and-i18n.md)。

AuthForm 和 LoginModal 通过[认证网关](src/features/auth/model/auth.api.ts)调用注册、登录、账户查询和登出接口。会话与错误处理见[认证契约](../docs/contracts/README.md#认证与字段错误)。[能力配置](src/features/auth/model/auth.capabilities.ts)仅在开发环境显式启用 Mock 时开放邮箱验证码、Google 登录、找回和修改密码等演示入口。

Vite 开发代理和 [Nginx](nginx.conf) 转发请求时都保留 `/api` 前缀。[Docker 镜像](Dockerfile)使用非 root 用户运行 Nginx。[入口页](index.html)加载 Google Fonts。请求超时、翻译代理和埋点配置见[运行配置](../docs/engineering/frontend/guides/runtime-config-and-vite.md)。
