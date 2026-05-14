# memory model

`opc-memory` 只沉淀长期有复用价值的信息，并按层次管理。

## Memory tiers

- `session`: 当前线程或当前一次工作流内短期有效的上下文
- `project`: 当前仓库、当前产品或当前业务线的稳定规则与决策
- `policy`: 公司规范、流程要求、审批要求、交付约束
- `delivery`: branch / commit / MR / pipeline 经验与常见阻塞模式
- `rca`: 复盘结论、根因模式、预防动作

## Write rules

1. 一次性临时噪音不写入 memory。
2. 可稳定复用的规则、决策、风险模式才写入。
3. 涉及敏感凭据时，只记录来源和使用边界，不记录原文。

## Read rules

1. `session` 优先级最高，用于当前链路恢复和连续执行。
2. `project` 和 `policy` 用于 planning、review、delivery 决策。
3. `rca` 用于失败后改进和预防。

## Output shape

每条 memory 至少包含：

- `tier`
- `topic`
- `summary`
- `reuse_rule`
- `scope`
- `sensitivity`
