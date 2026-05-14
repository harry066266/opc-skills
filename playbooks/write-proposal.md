# playbook: write-proposal

Uses protocol:

- `skills/opc/references/execution-model.md`
- `skills/opc/references/trigger-priority.md`

## Step 1

使用 `opc-context-intake` 收集背景、目标、限制条件。

## Step 2

使用 `opc-planner` 组织 proposal 结构和关键论据，并把 phase 推进到 `plan`。

## Step 3

使用 `editor` persona（通过 `opc-persona` 选择）优化文案清晰度。

## Step 4

使用 `opc-reviewer` 审核逻辑闭环后，由 `opc-reporter` 输出最终稿并更新 `last_report`。

## Step 5

如果提案后续要进入公司 GitLab 交付，可转到 `skills/opc/playbooks/company-delivery.md`。
