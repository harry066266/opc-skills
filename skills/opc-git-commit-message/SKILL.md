---
name: opc-git-commit-message
version: 0.1.0
description: 'OPC 公司规范 Git 提交信息 skill。生成、验证或修正符合公司规范的三段式 Git 提交信息：`<Jira ticket> <type> <subject>`。仅在用户明确要求生成 commit message、验证 commit message 或执行真实 `git commit` 时使用。'
---

# Git Commit Message

## When To Use

- 用户要求生成 commit message
- 用户要求验证 commit message 是否符合公司规范
- 用户要求执行真实 `git commit`

不要用于：

- 普通 git 日志、拉取、分支、回滚操作
- 没有明确提交意图的代码解释

## Required Inputs

- 真实 Jira ticket，或能从上下文可靠提取的 Jira ticket
- 变更概述，必要时通过 `git status` 和 `git diff` 获取
- 如果要真实提交，还需要已暂存文件或明确要提交的文件

## Rules

- 格式：`<task_id> <type> <subject>`
- `task_id` 必须是真实 Jira ticket
- `type` 必须是枚举值之一
- `subject` 不超过 30 字符，祈使语气，句尾无标点

## Steps

1. 先检查是否存在真实 Jira ticket；没有就拒绝。
2. 如用户未给完整 message，使用 `git status` / `git diff` 分析变更并推断最合适的 `type` 与 `subject`。
3. 组装 commit message。
4. 使用真实脚本验证：
   - `bash skills/opc/skills/opc-git-commit-message/scripts/validate_commit.sh "<message>"`
5. 只有验证通过，才允许执行：
   - `git commit -m "<message>"`
6. 如进入真实提交，按 `skills/opc/references/company-delivery-contract.md` 输出标准 handoff。

## Confirmation Rules

- 真实执行 `git commit` 前必须向用户确认或基于明确提交指令执行
- 如果用户只是让你“生成 message”，不要直接 commit

## Failure Handling

- 无真实 Jira ticket：拒绝
- subject 超过 30 字符：拒绝并要求精简
- type 不在枚举内：拒绝并给出有效类型
- 验证脚本失败：停止，不执行提交

## Outputs

- 规范化后的 commit message
- 验证结果
- `delivery_kind=commit`（真实提交时）
- `delivery_status`
- `evidence_id`（真实提交时通常为 commit sha）
- `confirmation_required`
- `compliance_notes`
- 若执行提交，则返回提交是否成功

## Allowed Types

- `feat`
- `fix`
- `perf`
- `refactor`
- `revert`
- `style`
- `docs`
- `test`
- `ci`
- `build`
- `chore`
- `skip`

## References

- Validator: `skills/opc/skills/opc-git-commit-message/scripts/validate_commit.sh`
- Evals: `skills/opc/skills/opc-git-commit-message/evals/evals.json`
