---
name: opc-state
version: 0.5.0
description: State management skill for OPC. Keeps session state minimal and consistent.
triggers:
  - opc-state
  - state update
  - 状态管理
---

# opc-state

## When To Use

- 总控或子流程需要读写状态
- 需要从缺失或损坏状态恢复

## Required Inputs

- 当前目标
- 当前阶段
- 当前 skill 链路

## Steps

1. 读取 `skills/opc/state/state.json`。
2. 按 `skills/opc/references/state-machine.md` 校验字段和值。
3. 更新 `goal`、`phase`、`active_skills`，必要时更新 `selected_persona`。
4. 如果当前流已经产出 route contract，同步更新：
   - `route_history`
   - `current_artifacts`
   - `pending_confirmations`
   - `dependency_status`
   - `handoff_payload`
   - `execution_trace_id`
5. 如果当前流存在多意图拆解，同步更新 `task_graph`。
6. 如果当前流创建了 OpenSpec change，同步更新 `last_change_id` 和 `last_capability`。
7. 如果当前流准备了设计上下文，同步更新 `design_context_ready` 和 `design_map_path`。
8. 如果当前流读取或写入复用记忆，同步更新 `memory_refs`。
9. 如果当前流应用 persona execution policy，同步更新 `persona_policy`。
10. 如果当前流发现了可复用的公司交付 fallback 凭据，可同步更新受管字段 `paas_mcp_access_token`。
11. 如果发生恢复，写入 `recovery_note`。

## Failure Handling

- 文件缺失：按默认状态重建
- 非法 phase：重置为 `intake`
- 非法 persona：回退到 `pm`
- `paas_mcp_access_token` 非字符串：重置为空字符串
- `route_history` / `pending_confirmations` 非数组：重置为空数组
- `current_artifacts` / `dependency_status` / `handoff_payload` 非对象：重置为空对象
- `execution_trace_id` 非字符串：重置为空字符串
- `task_graph` / `memory_refs` 非数组：重置为空数组
- `persona_policy` 非对象：重置为空对象

## Outputs

- 更新后的状态快照
- 与前一状态的差异摘要
- 恢复说明（如有）
- 最近一次 OpenSpec change 元数据（如有）
- 最近一次设计上下文元数据（如有）
- 公司交付 fallback 凭据状态摘要（如有，只说明是否已缓存，不回显原文）
- 最近一次 route contract 摘要与待确认项（如有）
- task graph / memory refs / persona policy 摘要（如有）
