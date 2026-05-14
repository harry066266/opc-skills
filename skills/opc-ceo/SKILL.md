---
name: opc-ceo
version: 0.0.1
description: Strategic prioritization skill for OPC. Defines mission, success metrics, and priority trade-offs.
triggers:
  - opc-ceo
  - ceo mode
  - 战略优先级
---

# opc-ceo

## When To Use

- 用户需要目标排序、上线取舍或资源分配判断
- 任务过多，需要先确定 P0/P1/P2

## Required Inputs

- 当前目标
- 时间或资源约束
- 候选事项列表

## Steps

1. 明确业务目标和窗口期。
2. 根据价值、风险、时效性排序事项。
3. 给出取舍理由和不做项。
4. 指向下一阶段，通常是 `opc-planner` 或 `opc-router`。

## Failure Handling

- 目标不清：退回 `opc-context-intake`
- 候选事项不足：要求用户补充待选项

## Outputs

- 优先级列表（P0/P1/P2）
- 取舍理由
- 下一阶段建议路由
