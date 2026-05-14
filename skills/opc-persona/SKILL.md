---
name: opc-persona
version: 0.2.0
description: Persona switching skill for OPC. Applies architect, pm, growth, or editor style contracts.
triggers:
  - opc-persona
  - persona
  - 角色切换
---

# opc-persona

## When To Use

- 需要切换输出风格或决策倾向
- 提案、架构、增长、项目管理内容需要统一口径

## Required Inputs

- 当前任务目标
- 所需 persona 名称，默认为 `pm`

## Steps

1. 在 `architect`、`pm`、`growth`、`editor` 中选择 persona。
2. 如果当前流是 PRD：
   - 默认选择 `pm`
   - 当主要问题是表达清晰度时，可追加 `editor`
3. 读取对应 `skills/opc/personas/*.md` 约束。
4. 按 `skills/opc/references/persona-execution.md` 提炼 persona execution policy。
5. 更新状态中的 `selected_persona` 与 `persona_policy`。
6. 将风格约束和决策偏置传递给后续 skill。

## Failure Handling

- persona 不存在：回退到 `pm`

## Outputs

- 当前角色选择
- 对应风格约束
- `persona_policy`
