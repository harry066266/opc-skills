---
name: opc-branch-management
version: 0.1.0
description: '**OPC 公司 GitLab 分支管理 skill**。当用户明确要求创建、列出、合并公司 GitLab 分支，或根据 Jira / tag 创建 feature、fix、release、dev 分支时必须使用。通过 `code-manager` MCP 或 HTTP fallback 执行远程分支操作，禁止直接 `git push` 创建远程分支。'
---

# Branch Management

## When To Use

- 用户明确要求创建、列出、合并公司 GitLab 远程分支
- 用户要求基于 Jira ticket 创建 feature 分支
- 用户要求从 tag 创建 fix 分支
- 用户要求从 master/main/dev 创建 dev 或 release 分支

不要用于：

- 普通本地 `git branch` / `git switch`
- GitHub 仓库分支管理
- 需要直接提交代码的场景

## Environment And Dependencies

- 优先依赖 `code-manager` MCP
- 如果当前会话没有 MCP，但有 `PAAS_MCP_ACCESS_TOKEN`，可用 `scripts/paas_mcp_http.py`
- 支持主机：
  - `gitlab.myhexin.com`
  - `gitlab-oversea.myhexin.com`
  - `gitlab-outer.myhexin.com`

如果仓库不在支持主机上，立即停止。

## Required Inputs

- 当前仓库上下文，必须先通过 `scripts/branch_context.py` 获取
- 分支操作类型：`list` / `create` / `merge`
- 对应参数：
  - dev / release: `create_from`
  - fix: `from_tag`
  - merge: `branch` + `target_branch`，若目标可推断则可后补

## Steps

1. 先运行 `python3 skills/opc/skills/opc-branch-management/scripts/branch_context.py` 获取仓库上下文。
2. 检查：
   - `supported` 是否为 `true`
   - `gitlab_url` 是否可用于 MCP
   - `repo_state` 是否为 `dirty`
3. 根据请求识别操作类型和分支类型。
4. 如需创建分支，使用 `scripts/branch_rules.py` 规范化名称并检查冲突。
5. 选择执行路径：
   - 有 `code-manager` MCP：直接调用
   - 无 MCP 但有 token：调用 `scripts/paas_mcp_http.py`
   - 两者都没有：停止
6. 按 `skills/opc/references/company-delivery-contract.md` 组织统一 handoff：
   - 仓库
   - 操作类型
   - 使用工具
   - 目标分支
   - 执行结果
   - 后续本地 checkout 建议（若适用）

## Confirmation Rules

- `dirty repo`：警告即可，不阻断
- 目标分支无法自动推断：必须先问用户
- fix 缺少 `from_tag`：必须先问用户
- dev / release 缺少 `create_from`：必须先问用户
- 分支名冲突：必须先说明冲突并给替代名

## Failure Handling

- 不支持的主机：停止并列出支持主机
- MCP 缺失且无 token：停止并说明当前环境不可执行
- tag 不存在：显示 `recent_tags`
- 来源分支不存在：显示可用分支列表
- 分支已存在：询问使用现有分支还是改名
- 远程调用失败：返回错误与建议，不伪造成功

## Outputs

- 结构化操作结果
- `delivery_kind=branch`
- `delivery_status`
- `tool_route`
- `evidence_id`（通常为 branch 名）
- `confirmation_required`
- `compliance_notes`
- 关键参数与选择依据
- 后续步骤建议

## References

- HTTP fallback: `skills/opc/skills/opc-branch-management/references/http-fallback.md`
- Quick ref: `skills/opc/skills/opc-branch-management/references/quick-ref.md`
- Context script: `skills/opc/skills/opc-branch-management/scripts/branch_context.py`
- Rules script: `skills/opc/skills/opc-branch-management/scripts/branch_rules.py`
