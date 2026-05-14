---
name: opc-research
version: 0.0.1
description: Research skill for OPC. Collects evidence from local docs, specs, and web sources.
triggers:
  - opc-research
  - research
  - 调研分析
---

# opc-research

## When To Use

- 用户要求调研、比较、证据整理或形成可引用结论
- 需要把本地资料和外部资料结合成建议

## Required Inputs

- 待验证问题
- 检索范围（本地、网络、两者）

## Steps

1. 明确待验证问题和比较维度。
2. 优先检查本地文档与已有 spec。
3. 如需要外部信息，再补充网络来源。
4. 输出事实、来源和不确定项，并交给 `opc-reporter`。

## Failure Handling

- 来源不足：明确“未证实”
- 网络不可用：只输出本地证据并说明限制

## Outputs

- 事实清单
- 来源链接或来源说明
- 不确定项与建议
