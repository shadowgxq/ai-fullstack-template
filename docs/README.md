# 文档地图

[根 AGENTS.md](../AGENTS.md) 规定全仓库的协作和授权范围，各端 `AGENTS.md` 只补充任务导航。改代码或设计按端查，改共享规则看[规则归属](#规则归属)。纯文档修改只看目标、直接引用和[验证范围](engineering/common/README.md#验证范围)。

## 按端定位

| 改动范围 | 协作入口 | 工程规范 | 设计稿与交接 |
|---|---|---|---|
| Web | [frontend/AGENTS.md](../frontend/AGENTS.md) | [页面、组件与状态](engineering/frontend/README.md) | [Web 设计](../frontend/design/README.md) |
| 微信小程序 | [miniprogram/AGENTS.md](../miniprogram/AGENTS.md) | [Taro、宿主与请求](engineering/miniprogram/README.md) | [小程序设计](../miniprogram/design/README.md) |
| 后端 | [backend/AGENTS.md](../backend/AGENTS.md) | [认证、业务事务与迁移](engineering/backend/README.md) | — |
| AI 服务 | [ai-service/AGENTS.md](../ai-service/AGENTS.md) | [工作流、恢复与 Evals](engineering/ai-service/README.md) | — |

代码修改遵循[公共代码质量](engineering/common/code-quality.md)，两个 Python 服务还共用 [Python 写法](engineering/common/python.md)。数据库、缓存、配置、运行环境或跨端验证按需查[公共工程细则](engineering/common/README.md)。各端的框架、分层和事务规则留在本端工程规范中。

## 规则归属

| 要解决的问题 | 在哪里查、在哪里改 |
|---|---|
| 用户要完成什么，如何验收 | [产品需求](product/README.md)记录使用方的真实需求和验收条件 |
| 两个客户端共享哪些设计 | [跨端设计](design/README.md)维护共享配色和通用交付约定。设计稿、视觉规范、Token 用法与交接归各客户端的 `design/` |
| 请求经过哪些服务，数据由谁写 | [全栈架构](architecture/README.md)列出当前链路、实现入口与回归用例。具体需求的跨端设计写入[业务技术方案](architecture/README.md#业务技术方案) |
| AI 服务准备如何扩展，为什么这样设计 | [Runtime 扩展设计](architecture/ai-service/agent-runtime-architecture.md)说明目标和验收条件，[ADR](architecture/ai-service/decisions/README.md)记录取舍和复议条件 |
| 接口现在接受和返回什么 | [跨端契约](contracts/README.md)解释状态、错误和调用约定。字段以提供方路由与 schema 为准，不手改[生成快照](contracts/generated/) |
| 如何拆分需求、交付和验收 | [交付流程](engineering/workflow/delivery.md)定义项目阶段和职责。[工具入口](engineering/workflow/tooling.md)登记 Skill 来源、版本与接入方式 |
| 当前要做什么，进度记在哪里 | [Manager 计划](../manager/plan.yaml)登记需求、批次和依赖。[OpenSpec Change](../openspec/changes/) 按[项目配置](../openspec/config.yaml)记录增量设计、规格、任务和验证 |
| 如何跟进用户反馈、查找历史修复 | 按[清单约定](../repairs/README.md)维护[问题清单](../repairs/issues.md)。已验收记录见[归档](../repairs/issues.archive.md) |

## 文档维护规则

- **一条规则只维护一次。** 在负责该规则的文档中修改，其他位置链接到相关章节。端内不另建公共文档、Manager、OpenSpec 或通用 Skill 副本。命令查服务 README 和 Makefile，依赖版本查 lockfile，格式查本端配置。
- **区分要求、实现和验收。** 用代码与契约核对当前行为，用批准的需求与方案判断预期。两者冲突时注明差异，保留决策依据，不按实现改写需求。只有实际执行的检查和验收才能作为相应证据。
- **写清约束的原因。** 能稳定判断的规则优先由类型、Lint 或测试验证。文档说明适用条件、取舍和失败后果，链接已有检查。外部参考注明来源和适用范围。入口与细则分开，参考 [Agent Skills 渐进加载](https://agentskills.io/specification#progressive-disclosure)。
- **分开长期规则与过程记录。** 对话和临时提示不进正文。执行指令归相应的 `AGENTS.md` 或 `SKILL.md`，运行时 prompt 归版本化资源。调用示例用代码块并标明示例。迁移、清理和验证记录放在对应 PR 或 Change。
- **修改后检查直接引用。** 同步导航、相对链接、REQ-ID 和任务引用，核对受影响的指引、活动问题和测试预期。删除失效说明，保留历史证据。

模板发布保留入口、工具配置和空任务索引，不携带业务 PRD、维护任务或历史验收报告。使用方项目保留进行中的任务和生效规格，按[归档与剪枝](engineering/workflow/tooling.md#显式归档与剪枝)处理历史。归档、合并和发布分别授权。
