---
name: opc-planner
version: 0.0.1
description: Planning skill for OPC. Breaks goals into executable tasks and milestones.
triggers:
  - opc-planner
  - plan mode
  - 任务拆解
---

# opc-planner

## When To Use

- 需要从目标进入执行计划
- 构建、提案、上线前需要任务拆解和验收标准

## Required Inputs

- 目标描述
- 优先级
- 资源与时限

## Steps

1. 定义范围和不做项。
2. 将目标拆成可执行任务与里程碑。
3. 补充依赖、风险和验收标准。
4. 必要时使用 `skills/opc/templates/plan.md` 输出计划。

## Failure Handling

- 目标过大：拆成多个阶段或子项目
- 优先级不明：退回 `opc-ceo`

## Outputs

- 任务列表
- 依赖与风险
- 交付节奏
- 验收标准
