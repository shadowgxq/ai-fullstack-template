# Agent Runtime 架构决策

架构决策记录（ADR）解释方案的取舍和重新评估的条件。`proposed` 表示待确认的提案，局部实现不代表整项决策获批。完整调用路径见[全栈架构](../../README.md)，后续方案见 [Runtime 扩展设计](../agent-runtime-architecture.md)。

| 要判断的问题 | 决策记录 | 对照当前实现 |
|---|---|---|
| 增加 Worker 副本能否直接扩容 | [0001 进程与存储](0001-processes-and-storage.md) | [Worker 会话锁](../../../../ai-service/src/ai_service/worker.py)限制同一数据库只能由一个 Worker 推进 |
| Checkpoint 能否判断外部请求是否已执行 | [0002 调用记录与恢复](0002-ledger-and-checkpoint.md) | [echo 恢复](../../../../ai-service/src/ai_service/workflows/echo.py)只涉及确定性计算，尚无付费调用记录 |
| 客户端断线后如何确认进度 | [0003 快照与事件](0003-api-events-contract.md) | [现有契约](../../../contracts/README.md)支持 JSON 轮询和按序号续读，SSE 仍在设计中 |
| 如何保证用户拿到审核过的版本 | [0004 不可变交付](0004-immutable-delivery.md) | [结果写入](../../../../ai-service/src/ai_service/infrastructure/store.py)保护终态，尚无产物审核和发布流程 |

决策状态以各记录页首为准，按实际批准情况更新。新方案取代旧决定时，保留原有理由和日期，在两份记录之间建立引用，并同步扩展设计与索引。
