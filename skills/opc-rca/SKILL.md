---
name: opc-rca
version: 0.0.1
description: Root cause analysis skill for OPC. Finds causes, contributing factors, and preventive actions.
triggers:
  - opc-rca
  - root cause analysis
  - 复盘根因
---

# opc-rca

## When To Use

- 用户要求定位失败原因、事故原因或偏差根因
- 需要形成修复动作和预防措施

## Required Inputs

- 事件描述
- 时间线
- 证据与日志

## Steps

1. 建立时间线和影响范围。
2. 区分直接原因、促成因素和系统性原因。
3. 使用 `skills/opc/templates/rca.md` 输出根因链路。
4. 把修复动作和预防措施移交给 `opc-reporter`。

## Failure Handling

- 证据不足：标记不确定项，禁止伪造根因
- 用户只需要风险判断而非 RCA：改走 `opc-reviewer`

## Outputs

- 根因链路
- 影响评估
- 修复与预防措施
