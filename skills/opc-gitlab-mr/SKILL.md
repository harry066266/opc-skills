---
name: opc-gitlab-mr
version: 0.1.0
description: 'OPC GitLab Merge Request 操作 skill。仅在用户明确要求查看、创建、评论、审批、合并、关闭或更新 GitLab MR/PR/合并请求时使用。通过 `scripts/query_mr.py` 调用 GitLab REST API。'
---

# GitLab MR

## When To Use

- 用户明确提到 MR / Merge Request / 合并请求 / GitLab PR
- 用户提供了 MR 链接、MR IID 或明确的 GitLab project path
- 用户明确要求：
  - 查看 MR
  - 查看 diff / 评论 / 流水线 / 提交
  - 创建 MR
  - 评论 MR
  - approve / unapprove
  - merge / close / update MR

不要用于：

- 本地代码 review
- 只有“帮我看看代码改动”但没有 GitLab MR 上下文的请求
- GitHub PR 操作

## Environment And Dependencies

- 环境变量 `GITLAB_TOKEN`
- Python 运行环境
- `requests` 依赖可用
- 脚本：`skills/opc/skills/opc-gitlab-mr/scripts/query_mr.py`

如果缺少 `GITLAB_TOKEN` 或 `requests`，立即停止并说明环境未就绪。

## Required Inputs

- `project path` 或脚本可解析的项目路径
- MR IID 或明确操作参数
- 对于 destructive actions，需要明确目标 MR 和用户意图

## Steps

1. 先确认这是 GitLab MR 场景，而不是泛化的 review 场景。
2. 检查 `GITLAB_TOKEN` 和脚本依赖是否可用。
3. 识别操作类型：
   - list / details / parse-diff / comment / batch-comments
   - create-mr / approve / merge / close / update
   - pipelines / commits / reply / labels
4. 只组装该操作所需的最小参数。
5. 调用 `python3 skills/opc/skills/opc-gitlab-mr/scripts/query_mr.py ...`
6. 输出结构化结果，并按 `skills/opc/references/company-delivery-contract.md` 统一 handoff 字段，明确：
   - 操作对象
   - 关键参数
   - API 结果
   - 后续建议

## Confirmation Rules

以下动作必须在执行前显式确认：

- `--merge`
- `--close`
- `--approve`
- `--unapprove`
- 更新 reviewer / labels / state
- 批量评论

查询类动作不需要额外确认。

## Failure Handling

- 缺少 token：停止并说明
- 缺少 `requests`：停止并说明 Python 依赖未就绪
- project path / MR IID 不明确：先问用户
- GitLab API 返回 404 / 401 / 403 / 422：原样说明错误原因，不伪造结果
- 行内评论行号无效：返回失败项并保留其他成功项

## Outputs

- 查询类：返回 MR、diff、评论、流水线或提交信息
- 变更类：返回操作结果、MR 状态变化和后续建议
- `delivery_kind=mr`（变更类动作时）
- `delivery_status`
- `tool_route=local-script`
- `evidence_id`（通常为 MR URL 或 IID）
- `confirmation_required`
- `compliance_notes`

## Safety Notes

- 本 skill 只能处理 GitLab MR，不自动处理 GitHub PR
- “review” 这个词本身不足以触发，必须有 MR 语境
- 合并、关闭、审批都视为高风险动作

## References

- Script: `skills/opc/skills/opc-gitlab-mr/scripts/query_mr.py`
- Evals: `skills/opc/skills/opc-gitlab-mr/evals/evals.json`
