# Web 配置与 Vite 代理

从 `frontend/` 运行项目命令。[vite.config.ts](../../../../frontend/vite.config.ts) 使用 `loadEnv(mode, process.cwd(), '')`，先核对工作目录、模式和[本端环境示例](../../../../frontend/.env.example)。命令见 [Web README](../../../../frontend/README.md)。

## 浏览器配置

[`runtime-config.ts`](../../../../frontend/src/shared/config/runtime-config.ts) 集中解析公开配置。`VITE_*` 在构建时写入浏览器产物，禁止放密钥。容器启动后改环境变量不会重写既有静态文件。

| 能力 | 配置与默认行为 |
|---|---|
| 业务请求 | `VITE_API_BASE_URL` 默认 `/api`，`VITE_API_TIMEOUT_MS` 默认 20000 毫秒。[请求客户端](../../../../frontend/src/shared/api/requestClient.ts)通过认证桥接读取 token，避免反向依赖 feature store |
| 认证数据源 | 默认 `api`。仅开发模式显式配置 `VITE_AUTH_DATA_SOURCE=mock` 时使用演示数据，生产构建和请求失败均不切换 |
| 可选翻译 | `VITE_TRANSLATION_API_BASE_URL` 默认 `/translation-api`，`VITE_TRANSLATION_TIMEOUT_MS` 默认 20000 毫秒。当前后端不提供此服务 |
| 可选埋点 | `VITE_UMAMI_SRC` 和 `VITE_UMAMI_WEBSITE_ID` 同时非空才加载脚本并上报 |

## 开发代理与构建

`DEV_*` 和 `BUILD_*` 由 Vite 读取。开发端口默认 5173，可通过 `DEV_SERVER_PORT` 调整。代理目标须为 HTTP 或 HTTPS 绝对地址，前缀以 `/` 开头。默认校验证书。

| 开发请求示例 | 代理行为 |
|---|---|
| `/api/v1/auth/me` | `DEV_PROXY_PREFIX` 默认 `/api`，`DEV_PROXY_TARGET` 默认 `http://127.0.0.1:8000`。转发时保留完整路径 |
| `/translation-api/example` | 仅设置 `DEV_TRANSLATION_PROXY_TARGET` 后启用。`DEV_TRANSLATION_PROXY_PREFIX` 默认 `/translation-api`，转发时去掉前缀，示例路径变为 `/example` |

Vite 将 `@` 映射到 `src`，对 React 和 React DOM 去重，加载 Tailwind 插件。构建目标为 `es2022`，只有 `BUILD_SOURCEMAP=true` 才输出 sourcemap。第三方依赖按 framework、data、ui、i18n 拆包，其他交给 Rollup。[路由](../architecture/technology-options.md#路由与宿主)仍同步加载，海报导出单独动态加载。

## 静态服务

项目用 Vite preview 检查静态构建，API 联调使用开发代理或本地 Compose。[Nginx](../../../../frontend/nginx.conf) 监听 8080，`/api/` 转发到 backend，缺失的 `/assets/` 返回 404，前端路由回退到 `index.html`。本地端口和生产要求见[公共运行环境](../../common/README.md#配置与运行环境)。
