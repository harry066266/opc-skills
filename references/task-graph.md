# task graph

当用户请求天然包含多个连续阶段或多个子目标时，OPC 可以把单一 dominant intent route 扩展为 task graph。

## Goal

在不破坏当前 phase model 的前提下，为未来多意图 orchestration 预留统一结构。

## Core concepts

- `task_id`: 子任务唯一标识
- `intent`: 子任务主意图
- `phase_owner`: 当前子任务主要归属阶段
- `dependencies`: 该子任务依赖的前置任务
- `status`: `pending` / `ready` / `in_progress` / `blocked` / `done`
- `artifacts_in`: 该子任务消费的 artifacts
- `artifacts_out`: 该子任务产生的 artifacts

## Minimal rules

1. 如果用户请求同时包含 PRD、OpenSpec、build、review、delivery 等多个阶段，可拆成多个 linked tasks。
2. task graph 是 route contract 的扩展，不替代当前 `phase` 字段。
3. 在未正式启用 graph execution 前，`opc-harness` 仍可只执行第一个 `ready` task，同时保留后续任务为 `pending`。
4. 任务间 handoff 仍使用 `artifact-contracts.md`。

## Example

```json
[
  {
    "task_id": "task-prd",
    "intent": "prd",
    "phase_owner": "plan",
    "dependencies": [],
    "status": "ready",
    "artifacts_in": ["brief"],
    "artifacts_out": ["prd"]
  },
  {
    "task_id": "task-build",
    "intent": "build",
    "phase_owner": "build",
    "dependencies": ["task-prd"],
    "status": "pending",
    "artifacts_in": ["plan", "prd"],
    "artifacts_out": ["build-result", "review-findings"]
  }
]
```
