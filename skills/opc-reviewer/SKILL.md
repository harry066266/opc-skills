---
name: opc-reviewer
version: 0.3.0
description: Review skill for OPC. Checks correctness, risk, and regressions before reporting.
triggers:
  - opc-reviewer
  - review
  - 质量评审
---

# opc-reviewer

## When To Use

- 构建流程完成后需要做风险检查
- 用户明确要求审查、回归检查或质量评估

## Required Inputs

- 变更结果或交付结果
- 验证记录
- 已知风险点
- 若请求包含 Figma，则必须已有 `design/design-map.md`

## Steps

1. 按正确性、兼容性、回归风险和测试完整性审查结果。
2. 若当前 change 绑定了 Figma 设计，读取 `design/design-map.md`，按其检查实现是否偏离设计。
3. 如请求明确针对 GitLab MR，可调用 `opc-gitlab-mr` 获取 MR diff、评论和状态。
4. 收集验证证据，区分：
   - 已验证
   - 未验证
   - 无法验证
5. 如果当前流包含 YAPI 协同动作，检查：
   - `yapi_status` 是否为真实完成而非仅计划
   - `yapi_output_paths` 是否与实现或同步结果一致
   - `yapi_open_issues` 是否仍阻断后续开发或交付
6. 形成 findings 列表，按严重级别排序。
7. 标记残余风险、测试缺口、设计偏差状态、YAPI 证据状态和交付证据状态。
8. 按 `skills/opc/references/artifact-contracts.md` 组织 review findings handoff。
9. 将结果移交给 `opc-reporter`。

## Failure Handling

- 缺少验证记录：降低置信度并明确测试缺口
- 用户请求的是 RCA：改走 `opc-rca`
- 有 Figma 链接但缺少可用 `design/design-map.md`：阻断，要求先完成 `opc-design-context`

## Outputs

- findings 列表
- `verification_status`：已验证 / 未验证 / 无法验证
- `verification_records`：测试、脚本、diff、MR、pipeline 等证据摘要
- `design_deviation_status`（如适用）
- `yapi_evidence_status`（如适用）
- `delivery_evidence_status`（如适用）
- 残余风险与建议
