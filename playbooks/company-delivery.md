# playbook: company-delivery

Uses protocol:

- `skills/opc/references/execution-model.md`
- `skills/opc/references/company-delivery-skills.md`
- `skills/opc/references/dependency-policy.md`

## Step 1

使用 `opc-router` 判断当前请求属于分支、提交、MR 还是流水线操作。

## Step 2

使用 `opc-tool-discovery` 检查本地公司交付 skill 是否可用，并声明高风险动作是否需要确认。

## Step 3

根据请求类型调用对应本地 skill：

- `opc-branch-management`
- `opc-git-commit-message`
- `opc-gitlab-mr`
- `opc-pipeline-run`

## Step 4

由 `opc-reviewer` 或 `opc-reporter` 汇总操作结果、风险、缺失依赖和下一步。
