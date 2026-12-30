# AI 服务测试与 Evals

按[公共验证范围](../../common/README.md#验证范围)选择检查。代码变化对受影响的 Python 文件执行 Ruff。运行方式见 [AI README](../../../../ai-service/README.md) 和 [Makefile](../../../../ai-service/Makefile)。

## 按变化选择验证

| 改动 | 直接证据 | 现有入口 |
|---|---|---|
| DTO、配置、认证、状态更新或图路由 | 非法输入、权限拒绝、内存图的结果与退出条件。新增 reducer 时补乱序和重放 | [test_unit.py](../../../../ai-service/tests/test_unit.py) |
| 注册表、输入隔离和执行异常 | 未知 ID 被拒绝，异常能传给调用者 | [test_runtime.py](../../../../ai-service/tests/test_runtime.py) |
| CLI、自检、日志或恢复入口 | 离线无外连、开始与恢复均用同步持久化、输入不匹配时不执行、日志脱敏 | [test_bootstrap.py](../../../../ai-service/tests/test_bootstrap.py) |
| Store、迁移、Worker 或 Checkpoint | 真实 PostgreSQL 下的同键并发、请求冲突、scope 隔离、第二 Worker 被拒、失锁保护、发布前恢复和终态防覆盖 | [test_postgres.py](../../../../ai-service/tests/test_postgres.py) |
| 独立进程与持久化版本 | 从其他工作目录启动 CLI Worker，拒绝未注册的历史版本 | [test_postgres_bootstrap.py](../../../../ai-service/tests/test_postgres_bootstrap.py) |
| 公开 API 和跨端调用 | [契约快照与消费者](../../../contracts/README.md)、实际 HTTP 行为，必要时复核独立进程协作 | [smoke.py](../../../../scripts/smoke.py) |

`make -C ai-service check` 执行 Ruff 和 pytest。PostgreSQL 测试只接受显式的 `AI_TEST_DATABASE_URL`，库名须以 `_test` 结尾。隔离 scope、Run 和 fixture，不清空共享库。未配置时跳过，不能据此声称恢复验证通过。`make smoke` 依赖已启动的服务。

包入口、依赖或资源变化时，核对[安装包检查](../../../../.github/workflows/verify.yml)。CI 将 wheel 以 `--no-deps` 装入现有环境，离开源码目录并清除 `PYTHONPATH` 后验证 module 和 console 入口。`check-offline` 只覆盖安装资源、注册与 schema 对齐、内存 echo 和恢复，数据库就绪需另验。

## 三类证据不能互相替代

| 证据 | 能回答的问题 | 条件 |
|---|---|---|
| 确定性测试 | 固定输入下，协议、权限、分支和恢复决策是否正确 | 使用可控依赖，验证输出、持久化结果及实际调用次数。echo 的结论只覆盖 echo |
| 录制回放（扩展时） | 修改前后，同一份响应能否被正确解析 | 在允许留存的范围内保存脱敏的请求与原始响应，记录适配器、schema 和 prompt 的版本及独立预期。缺样本时失败，禁止自动调用真实模型 |
| 真实调用与 Evals（扩展时） | 指定模型在给定证据、时间与预算下是否满足任务要求 | 事先固定场景、输入、成功条件和判定方式。对被评模型和模型裁判分别确认供应商、授权与预算，保存结果和限制 |

回放样本要包含拒绝、错误、截断、空结果和用量缺失。回放只能复现已录制的响应，进程中断仍需单独注入故障。当前模板没有模型样本、业务金标或 Evals CLI。

比较 prompt 或工具策略时，对同批样本做配对评测，记录 case ID、数据版本、模型与配置、时间、用量、成本和失败样本。可计算的断言用独立预期核对。模型裁判需有版本化评分规则、独立校准与证据，无法可靠判定时保留给人工复核。

分别报告测试进程退出状态、实际交付、质量判定和人工偏好。不能只统计成功返回的样本，也不能用自评、放宽金标或切回 echo 证明质量提升。

## 故障注入

按[故障场景](../../../architecture/ai-service/agent-runtime-architecture.md#启用与验收)选择中断位置。扩展时覆盖请求发送前后、响应落库后、正式发布前后、重复或过期回答、取消后的迟到响应、观测失败及旧 State 或 Saver 升级。逐项核对重启后保存了什么、能否继续、是否多发请求或重复发布。
