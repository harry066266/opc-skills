---
name: opc-openspec-change
version: 0.1.0
description: OpenSpec change generation skill for OPC. Turns repository requirements into real OpenSpec change bundles with proposal, tasks, and spec delta files.
triggers:
  - opc-openspec-change
  - openspec proposal
  - change bundle
  - 需求提案
---

# opc-openspec-change

## When To Use

- 用户提出新功能、能力增强或行为变更，希望先进入规范化提案流程
- 当前仓库应优先走 OpenSpec，而不是直接写自由形态文档
- 需要把需求直接落到 `openspec/changes/<change-id>/`

## Required Inputs

- 经 `opc-context-intake` 整理后的需求背景、目标、约束和开放问题
- 当前仓库的 OpenSpec 现状：
  - `openspec list`
  - `openspec list --specs`
  - 相关 spec 或 change（如能识别）
- 若请求包含 Figma，则必须已有 `openspec/changes/<change-id>/design/design-map.md`

## Steps

1. 先判断这次需求更像：
   - 修改已有 capability
   - 新增 capability
   - 仍然不清楚但必须先起草
2. 选择 verb-led、kebab-case 的 `change-id`，优先使用：
   - `add-...`
   - `update-...`
   - `remove-...`
   - `refactor-...`
3. 若请求包含 Figma，先确认 `opc-design-context` 已准备好 `design/` 与 `design/design-map.md`。
4. 在 `openspec/changes/<change-id>/` 下创建真实文件：
   - `proposal.md`
   - `tasks.md`
   - `specs/<capability>/spec.md`
   - `design.md` 仅在跨模块或存在架构决策时创建
5. `proposal.md` 至少写清：
   - Why
   - What Changes
   - Impact
   - 已知假设与开放问题（如有）
   - 若有设计输入，引用 `design/design-map.md`
6. `tasks.md` 必须写成可执行 checklist，而不是泛化标题。
7. `spec delta` 必须使用 OpenSpec 正式格式：
   - `## ADDED|MODIFIED|REMOVED|RENAMED Requirements`
   - 每个 requirement 至少一个 `#### Scenario:`
8. 运行 `openspec validate <change-id> --strict`，如果失败则修正后再交给 `opc-reporter`。
9. 将 `change-id`、`capability` 和创建的文件路径传给状态与汇报层。

## Failure Handling

- capability 判断不完全确定：选择最接近的 capability，并在 `proposal.md` 写明假设
- 无法确定是否新增或修改：优先用 `update-...` 并在 proposal 里注明待确认
- 严格校验失败：不要交付不合规 bundle，必须先修正再结束
- 用户其实只想讨论想法、不想创建文件：回退到 `opc-prd` 或 `opc-context-intake`
- 有 Figma 链接但缺少可用设计资产：阻断，要求先完成 `opc-design-context`

## Outputs

- `change-id`
- 目标 capability
- 已创建的 OpenSpec 文件列表
- 严格校验结果
- 设计资产路径（如适用）
