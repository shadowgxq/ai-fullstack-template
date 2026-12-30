# ADR-0001 API 与单 Worker 共用一个包和持久存储

> 2026-09-16 · `proposed`

## 问题

客户端断开后，Run 仍要继续执行。API 与 Worker 必须能读到同一份运行记录和产物，首期还要控制部署与故障恢复的复杂度。

## 决定

API 和 Worker 使用同一版本的 `ai-service` 包，在独立进程中运行。首期在单机运行一个 Worker，用 PostgreSQL 持久化命令。引入文件产物后，Worker 将正文写入共享的 Artifact Store，API 校验访问权限后只提供正式产物。

## 取舍

- 请求连接可能中断，FastAPI `BackgroundTasks` 本身也不保存可恢复的命令。持久队列让 Worker 重启后仍能找到未完成的工作。
- 单 Worker 简化执行权管理，代价是长任务会阻塞后续任务，单机故障会同时影响两个进程。首期不额外部署 Celery、Redis 队列或 Kubernetes。
- 两台机器各用本地目录会导致 API 读不到 Worker 写入的正文。分机前必须换成两端都能访问的持久存储。公开试用前要落实认证、资源隔离、配额以及数据库和产物的一致备份。

## 何时复议

压测证明单 Worker 无法满足负载，或部署需要分机、弹性扩容时，用新 ADR 说明对象存储、命令认领（claim）、心跳、旧执行者隔离（fencing）和共享限流。按[现有会话锁](../../../../ai-service/src/ai_service/worker.py)的实现，第二个 Worker 无法取得执行权。

[返回决策索引](README.md)
