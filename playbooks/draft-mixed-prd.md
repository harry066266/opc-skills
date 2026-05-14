# playbook: draft-mixed-prd

Uses protocol:

- `skills/opc/references/execution-model.md`
- `skills/opc/references/trigger-priority.md`

## Step 1

使用 `opc-context-intake` 收集需求背景、目标、约束、已有材料和待确认问题。

## Step 2

如果需求定义依赖竞品、用户、行业或历史方案证据，先插入 `opc-research`，只补与需求边界直接相关的证据。

## Step 3

如果输入包含 Figma 或设计图片，先运行 `opc-design-context`，准备 `design/design-map.md` 作为正式输入。

## Step 4

通过 `opc-persona` 选择 `pm` 或 `editor`：

- 需要更强的产品定义时优先 `pm`
- 需要更清晰的结构表达时可补 `editor`

## Step 5

使用 `opc-prd` 按 `skills/opc/templates/mixed-prd.md` 产出混合型 PRD 草稿。

## Step 6

使用 `opc-pm-review` 做 PM 质量门，检查目标、范围、验收、依赖、风险和工程交接是否完整。

## Step 7

由 `opc-reporter` 输出最终稿，并明确：

- 已确认内容
- 关键假设
- 剩余开放问题
- 是否可以进入 `opc-builder`
