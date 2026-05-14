---
name: opc-memory
version: 0.1.0
description: Memory management skill for OPC. Captures reusable context, decisions, and lessons learned.
triggers:
  - opc-memory
  - memory
  - 记忆沉淀
---

# opc-memory

## When To Use

- 需要沉淀可复用经验、决策记录或 RCA 结论
- 某次执行后产生了值得复用的模板化经验

## Required Inputs

- 决策、风险或复盘结论
- 需要复用的上下文

## Steps

1. 按 `skills/opc/references/memory-model.md` 判断应该写入哪个 memory tier。
2. 提取长期有效的信息。
3. 区分一次性细节和可复用规则。
4. 对敏感信息只记录来源和使用边界，不记录原文。
5. 形成结构化记忆条目，并同步 `memory_refs` 摘要。
6. 如有必要，将摘要回写到 `last_report`。

## Failure Handling

- 输入全是临时噪音：只保留决策和经验，不沉淀细枝末节

## Outputs

- 结构化记忆条目
- 可复用建议
- `memory_refs`
