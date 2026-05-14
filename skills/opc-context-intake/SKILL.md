---
name: opc-context-intake
version: 0.4.0
description: Context intake skill for OPC. Collects goals, constraints, and current baseline.
triggers:
  - opc-context-intake
  - intake
  - 需求澄清
---

# opc-context-intake

## When To Use

- 用户目标模糊
- 需要补齐背景、约束、已有进展或交付预期
- `opc-harness` 的 clarification gate 产出 `needs_answer`

## Required Inputs

- 用户当前请求
- 任何已有材料

## Steps

1. 提炼当前目标。
2. 先查看本地可得上下文，避免询问仓库、设计或相邻代码已经能回答的问题。
3. 按 `skills/opc/references/clarification-gate.md` 判断阻塞问题、可默认假设和可延后问题。
4. 如果存在阻塞问题，一次只问一个问题，优先给 2-4 个互斥选项，并说明推荐项。
5. 收集约束、资源、已有进展和期望交付。
6. 如果目标是 PRD / 需求文档，额外收集：
   - 目标用户或受影响对象
   - 当前问题或改动动机
   - 范围边界和非目标
   - 预期验收方式
   - 技术或发布约束
7. 如果目标是 OpenSpec change，额外收集：
   - 是否更像新增能力还是修改已有能力
   - 可疑的目标 capability
   - 是否已有相关 change 或 spec
   - 允许先写入的假设与开放问题
8. 如果输入包含 Figma 或设计图片，额外收集：
   - 原始 Figma URL 或图片来源
   - 该设计对应的 change 或需求范围
   - 是否要求 proposal / PRD / build / review 严格按设计执行
9. 用 `skills/opc/templates/brief.md` 产出标准 brief。
10. 将结果移交给 `opc-planner`、`opc-prd`、`opc-openspec-change`、`opc-design-context` 或其他目标 skill。

## Failure Handling

- 用户仍未提供关键背景：保留最小 brief，并明确不确定项
- 用户暂不回答阻塞问题：不要把阻塞项改写成已确认需求；将 `clarification_status` 标为 `needs_answer` 或按用户授权转为 `assumed_continue`

## Outputs

- 标准 brief
- `clarification_status`
- `blocking_questions`
- `default_assumptions`
- `deferred_questions`
- 仍待确认的问题列表
- 面向 PRD 的关键上下文字段（如适用）
- 面向 OpenSpec change 的 capability / scope 线索（如适用）
- 面向设计上下文的 Figma / 图片线索（如适用）
