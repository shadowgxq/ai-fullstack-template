# AI Fullstack Template

这个仓库提供 Web 应用、业务后端、可选的微信小程序和独立的 AI 服务。两个客户端共用账户接口。AI 服务目前只运行 `echo.v1`，将输入文本原样返回，用于验证任务持久化和故障恢复。业务页面尚未接入 AI，默认不会调用付费模型。

| 应用 | 主要职责 | 技术栈 |
|---|---|---|
| [Web](frontend/README.md) | 注册、登录、主题、国际化和组件示例 | React、TypeScript、Vite |
| [微信小程序](miniprogram/README.md)（可选） | 已有账户登录、微信原生能力和组件示例 | Taro、React、Webpack |
| [业务后端](backend/README.md) | 用户身份、业务 API、事务和凭证撤销 | FastAPI、SQLAlchemy、Alembic、PostgreSQL、Redis |
| [AI 服务](ai-service/README.md) | 接收和查询 Run，由独立 Worker 执行工作流 | FastAPI、LangGraph、PostgreSQL |

从[文档地图](docs/README.md)查找[产品需求](docs/product/README.md)、[全栈架构](docs/architecture/README.md)、[接口契约](docs/contracts/README.md)和各端工程规范。复制模板后，由使用方建立业务需求和交付计划。

## 本地启动

需要 Docker Engine 或 Docker Desktop、支持 `--wait` 的 Compose v2、Make 和 Python 3.12。Windows 推荐 WSL2。首次使用可从 [.env.example](.env.example) 创建根目录的 `.env`，已有配置请保留。

| 需要运行的服务 | 构建并启动 | 启动后检查 |
|---|---|---|
| Web、后端、PostgreSQL 和 Redis | `make up-web` | `make smoke-web` |
| 上述服务加上 AI API 和 Worker | `make up` | `make smoke` |

没有 Make 时，完整环境可直接运行以下命令。

```bash
docker compose up --build -d --wait --wait-timeout 180
python3 scripts/smoke.py
```

默认入口为 [Web](http://localhost:8080)、[后端 API](http://localhost:8000/docs)和 [AI API](http://localhost:8001/docs)。[本地 Compose](compose.yml) 使用开发凭证，端口只绑定回环地址。smoke 会写入测试账户，完整检查还会创建 Run，只能在本地开发环境执行。

首次创建数据卷时，PostgreSQL 初始化脚本为两个服务分别建库和分配角色。Compose 在启动相应服务前运行迁移。`make down` 或 `docker compose down` 停止服务并保留数据卷。迁移失败时先排查对应迁移进程，避免删卷丢失数据。

## 本地热更新

需要 Node 22、pnpm 10.33.0、Python 3.12、uv 和 Docker。先停止占用相同端口的容器。首次开发时，分别从 [Web](frontend/.env.example)、[后端](backend/.env.example)和 [AI 服务](ai-service/.env.example)的示例创建各目录的 `.env`。服务密钥只配置在服务端。

```bash
make install
make infra
make migrate
```

分别在独立终端执行 `make dev-frontend` 和 `make dev-backend`。Vite 默认监听 `5173`，通过 `/api` 代理访问后端。需要 AI 服务时，再分别执行 `make dev-ai` 和 `make worker`。

## 可选微信小程序

小程序单独管理依赖、构建和发布。`make install`、`make up` 和 `make check` 不包含小程序。

1. 使用 `make install-miniprogram` 安装依赖，按[后端连接说明](miniprogram/README.md#后端连接)配置服务地址并准备测试账户。
2. 用 `make dev-miniprogram` 监听编译，按[本地开发说明](miniprogram/README.md#本地开发)导入微信开发者工具。
3. `make check-miniprogram` 运行本端检查。`make build-miniprogram` 构建并检查产物，上传和提审需另行授权。

## 复制模板后的视觉初始化

默认沿用现有设计。需要清理示例或重建视觉体系时，在 Codex 中显式调用 [`$project-init`](.agents/skills/project-init/SKILL.md)。`cleanup` 和 `rebuild` 的范围见[初始化指南](docs/engineering/frontend/guides/project-bootstrap.md#复制模板后的视觉初始化)。

设计稿与端内规范分别见 [Web 设计](frontend/design/README.md)和[小程序设计](miniprogram/design/README.md)，共用约定见[设计交接](docs/design/design-handoff.md)。

## 交付与验证

[协作入口](AGENTS.md)说明修改和验证权限。按[交付流程](docs/engineering/workflow/delivery.md)在 Manager 中安排阶段，在 OpenSpec Change 中跟进实施与验证。用户反馈、处理记录和人工验收见[问题清单](repairs/README.md)。

| 命令 | 检查范围 |
|---|---|
| `make docs` | 文档导航、正文、问题链接和脚本回归测试，只需 Python 标准库 |
| `make architecture` | Python 静态导入和事务边界 |
| `make check` | 前两项、Web、后端和 AI 服务各自的检查，以及 OpenAPI 快照漂移 |

契约有变化时按[生成顺序](docs/contracts/README.md#生成与校验)更新快照和消费者。[仓库 CI](.github/workflows/verify.yml) 另用真实 PostgreSQL 测试 AI 恢复与排他执行，并用 Compose 验证两种启动方式。各项检查的适用范围见[工具入口](docs/engineering/workflow/tooling.md#计划与检查入口)。
