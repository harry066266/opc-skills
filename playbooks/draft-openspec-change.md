# playbook: draft-openspec-change

Uses protocol:

- `openspec/AGENTS.md`
- `skills/opc/references/execution-model.md`
- `skills/opc/references/trigger-priority.md`

## Step 1

使用 `opc-context-intake` 收集需求背景、目标、约束、是否已有相关 spec/change，以及任何必须保留的开放问题。

## Step 2

如果需求需要额外证据才能正确界定 capability，可按需插入 `opc-research`，但只补充会影响 proposal 判断的部分。

## Step 3

如果输入包含 Figma 或设计图片，先运行 `opc-design-context`：

- 自动更新项目级 `openspec/AGENTS.md`
- 准备 `openspec/changes/<change-id>/design/`
- 生成 `design/design-map.md`
- 没有可用 Figma MCP 时直接阻断

## Step 4

使用 `opc-openspec-change`：

- 检查现有 specs 和 active changes
- 选择 `change-id`
- 生成 `proposal.md`
- 生成 `tasks.md`
- 生成至少一个 `spec delta`
- 运行严格校验

## Step 5

由 `opc-reporter` 输出：

- `change-id`
- capability
- 已创建文件
- 关键假设
- 下一步是否需要审批或继续实现
