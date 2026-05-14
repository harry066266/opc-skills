---
name: opc-pm-review
version: 0.1.0
description: PM quality-gate skill for OPC. Reviews mixed PRD drafts for scope clarity, acceptance quality, and engineering handoff completeness.
triggers:
  - opc-pm-review
  - pm review
  - prd review
  - 需求评审
---

# opc-pm-review

## When To Use

- `opc-prd` 完成初稿后，需要做 PM 视角的质量门
- 需要检查 PRD 是否足够清晰，能否直接交给产品和研发
- 用户明确要求“评审需求文档 / 查缺补漏 / 看是否能开工”

## Required Inputs

- `opc-prd` 产出的混合型 PRD 草稿
- 当前假设、风险和待确认项
- 可选的上游 brief 或研究结论
- 若请求包含 Figma，则必须已有 `design/design-map.md`

## Steps

1. 检查产品定义部分是否完整：
   - 问题是否清晰
   - 目标与非目标是否分离
   - 用户和场景是否明确
   - 范围是否有边界
   - 如有设计输入，是否与 `design/design-map.md` 一致
2. 检查工程交接部分是否完整：
   - 验收标准是否可测试
   - 技术影响和实现约束是否具体
   - 测试与发布注意事项是否缺失
3. 检查治理信息：
   - 是否明确风险、依赖、开放问题
   - 是否把假设和事实分开
4. 对发现的问题按三类输出：
   - blocker：不补齐就不适合交付
   - gap：建议补齐但不一定阻断
   - note：可选增强项
5. 如果没有 blocker，则批准进入 `opc-reporter`。

## Failure Handling

- 文档结构不完整：退回 `opc-prd` 重写缺失部分
- 只有产品视角没有研发交接：标记为 blocker
- 只有技术改动点没有问题定义：标记为 blocker
- 信息不足无法判断：保留不确定项，不给伪通过结论
- 有 Figma 链接但缺少可用 `design/design-map.md`：阻断，要求先完成 `opc-design-context`

## Outputs

- PM 审核结论：approved / revise
- blocker / gap / note 清单
- 给 `opc-reporter` 的最终交付建议
