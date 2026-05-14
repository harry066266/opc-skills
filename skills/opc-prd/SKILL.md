---
name: opc-prd
version: 0.1.0
description: PM-oriented PRD drafting skill for OPC. Converts ambiguous requests into a mixed PRD for product alignment and engineering handoff.
triggers:
  - opc-prd
  - prd
  - 需求文档
  - 混合型 PRD
---

# opc-prd

## When To Use

- 用户希望把模糊需求整理成产品和研发都能使用的需求文档
- 已经完成基础澄清，需要产出正式 PRD
- 需要在进入 `opc-builder` 前先固定目标、范围、验收和工程约束

## Required Inputs

- `opc-context-intake` 产出的背景和约束
- 可选的研究结论、竞品信息或用户证据
- 明确或待确认的业务目标、范围、交付预期
- 若请求包含 Figma，则必须已有 `design/design-map.md`

## Steps

1. 先确认当前目标是“需求定义”而不是 proposal、计划拆解或直接开发。
2. 读取 `skills/opc/templates/mixed-prd.md` 作为唯一结构模板。
3. 若当前 change 绑定了 Figma 设计，先读取 `design/design-map.md` 并把它作为产品定义依据。
4. 先写产品定义部分：
   - 背景与问题
   - 目标与非目标
   - 用户与场景
   - 范围边界
   - 关键流程
5. 再写工程交接部分：
   - 验收标准
   - 技术影响与实现约束
   - 测试与发布注意事项
   - 风险与开放问题
6. 对每一节明确区分“已知结论”“推断”“待确认项”，不要把假设写成事实。
7. 如果关键信息缺失，先保留结构完整的草稿，再把缺口显式交给 `opc-pm-review`。

## Failure Handling

- 用户其实要的是 proposal：回退到 `opc-planner` + `write-proposal` playbook
- 用户其实要的是任务拆解：回退到 `opc-planner`
- 背景严重不足：回退到 `opc-context-intake`，并列出最少待确认项
- 证据不足但必须继续：保留“Assumption”与“Open Questions”，不伪造用户或业务结论
- 有 Figma 链接但缺少可用 `design/design-map.md`：阻断，要求先完成 `opc-design-context`

## Outputs

- 一份完整的混合型 PRD 草稿
- 需要 PM 质量门检查的缺口列表
- 可直接交给 `opc-pm-review` 的结构化 handoff
