# 工具入口与检查范围

## 全局 Skill 与共用协议

通用 Skill 来源为 [shadowgxq/skills](https://github.com/shadowgxq/skills)。执行前以客户端提供的实际路径为准，核对所需入口、共同协议与引用能否读取。Codex 用户级常见安装位置为 `$HOME/.agents/skills/`。项目只保存本地接入配置与业务资料。

| 用途 | 需要核对的入口和依赖 |
|---|---|
| Manager 规划、执行与归档 | 按任务读取 `manager-*/SKILL.md`、安装根目录的 `MANAGER-WORKFLOW.md` 及所需引用、模板和脚本 |
| 设计、制稿、实现与验收 | `ui-ux-delivery`、`pencil-design`、`design-to-code`、`design-qa` 共用 `DESIGN-WORKFLOW.md`。Pencil MCP 或 CLI 的可用性需单独核对 |
| 收集反馈与修复 | 仅在用户显式调用 `$issue-collect` 时使用该 Skill 整理[问题清单](../../../repairs/README.md)。有明确修复授权时，按 `issue-collect/references/batch-fix-prompt.md` 处理实际清单中的指定范围 |

Manager 与设计入口、共同协议和必要资源按同一来源完整安装、更新。缺依赖时说明具体缺项，项目不复制通用 Skill、角色文件或控制器。模型与权限由宿主提供，项目分工见[交付流程](delivery.md#一个需求一个跨端交付单元)。

## OpenSpec 与项目入口

[项目 Skill 目录](../../../.agents/skills/)保留 CLI 生成的 propose、explore、update、apply、sync-specs、archive 六个入口及[目标标记](../../../.agents/skills/.openspec-target)。生成版本与[仓库 CI](../../../.github/workflows/verify.yml) 均为 `@fission-ai/openspec@1.13.1`。执行时核对实际 CLI 版本与 `--help`。升级用对应 CLI 的 init 或 update，禁止手改生成文件或重复安装同名入口。

按需安装并核对版本的命令如下。

```bash
npm install --global @fission-ai/openspec@1.13.1
openspec --version
```

[项目视觉初始化](../../../.agents/skills/project-init/SKILL.md)是本仓库独立维护的入口。[元数据](../../../.agents/skills/project-init/agents/openai.yaml)设为 `policy.allow_implicit_invocation: false`，仅显式调用 `$project-init` 时按[初始化指南](../frontend/guides/project-bootstrap.md#复制模板后的视觉初始化)执行。复制模板时保留 `.agents/`。客户端未发现入口时检查路径和加载状态，机制见 [Skill 元数据说明](https://developers.openai.com/codex/skills/)。

## 计划与检查入口

按[公共验证范围](../common/README.md#验证范围)选择检查。下表说明各入口能验证什么，命令定义以[根 Makefile](../../../Makefile)和对应 CI 为准。

| 对象 | 检查入口与范围 |
|---|---|
| 新计划或实质修订 | 按全局 `manager-plan-from-doc/references/plan-format.md` 检查[计划](../../../manager/plan.yaml)。配套 `scripts/check_plan.py` 只读核对结构和依赖，不能证明实现与验收 |
| OpenSpec | 单个 Change 用 `openspec validate <change-id> --strict --no-interactive`。CI 的 `manager` job 用 `openspec validate --all --strict --no-interactive` 检查活动 changes 与 specs，不读取个人 Skill 或 Manager 计划 |
| 文档与工程边界 | `make docs` 检查文档导航、正文和本地链接，核对问题索引与归档跳转的 ID，并运行仓库脚本测试。`make architecture` 检查 Python 导入方向与事务边界 |
| 常规工程检查 | `make check` 包括以上仓库检查、Web、后端、AI 服务的本端检查及契约漂移。小程序使用独立的 `make check-miniprogram`，构建与产物检查由 `make build-miniprogram` 执行 |
| 服务联调 | Web 与后端使用 `make up-web`、`make smoke-web`。含 AI 服务的完整栈使用 `make up`、`make smoke`。启动与构建须在授权范围内 |
| 浏览器验收 | 当前任务明确要求时查[浏览器验收入口](../../../scripts/browser/README.md)。代码、独立审查、实际交互和人工验收分别记录 |

## 显式归档与剪枝

使用全局 `manager-archive-completed` 核对代码与阶段检查、必要人工验收和归档授权，再按真实 OpenSpec CLI 归档。归档、PR 合并、生产发布各自需要授权。

保留仍被依赖的记录和可追溯的完成依据。禁止手工搬目录或改写封存内容。全局工具升级不触发旧计划迁移、历史剪枝或重新验收。
