---
name: opc-trigger
version: 0.4.0
description: Trigger management skill for OPC. Detects intent signals and starts the correct flow.
triggers:
  - opc-trigger
  - trigger
  - 触发策略
---

# opc-trigger

## When To Use

- 需要维护触发词规则
- 需要解释某个请求为何命中某条链路

## Required Inputs

- 用户请求文本

## Steps

1. 使用 `skills/opc/references/trigger-priority.md` 判断触发组。
2. 检查是否存在冲突词。
3. 如果请求中存在 Figma URL 或设计图片，标记需要先进入 `opc-design-context`。
4. 如果命中 OpenSpec 组，确认用户是在提出仓库变更需求，而不是闲聊或仅讨论想法。
5. 如果命中 PRD 组，确认用户是在要求“输出文档”而不是“直接改代码”。
6. 如果当前请求明确提到 YAPI，并且目标是接口生成、Controller 协议分析或接口同步，标记该请求需要在 build-stage route 中插入 `opc-yapi`。
7. 输出主触发组和建议路由。

## Failure Handling

- 仅出现泛词：不直接触发，退回 `opc-context-intake`

## Outputs

- 命中触发组
- 冲突说明
- 建议路由
- 是否需要先进入 PRD 流
- 是否需要先进入 OpenSpec change 流
- 是否需要先进入 design-context 流
- 是否需要在 build-stage route 中插入 `opc-yapi`
