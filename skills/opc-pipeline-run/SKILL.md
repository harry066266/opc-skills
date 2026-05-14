---
name: opc-pipeline-run
version: 0.2.0
description: 'OPC 公司 CICD 流水线触发 skill。仅在用户明确要求触发、重跑、按分支构建、按版本发布或查询刚触发的运行状态时使用。只负责触发并立即回读状态，不负责失败分析和灰度单。'
---

# Pipeline Run

## When To Use

- 用户明确要求跑流水线、重跑、按分支触发、按版本发布
- 用户提供了 `pipelineId`、`app_id`、分支、版本、环境中的一部分，并希望触发公司 CICD 平台运行

不要用于：

- 创建新流水线
- 分析失败原因
- 灰度发布单提交
- 发布后 runtime / pod 追踪

## Environment And Dependencies

- 优先依赖 `cicd` MCP
- 如果 MCP 不可用但有 `PAAS_MCP_ACCESS_TOKEN`，可用 HTTP fallback
- HTTP fallback 的 token 读取顺序：
  1. 先读 `opc-state` 中已缓存的 `paas_mcp_access_token`
  2. 若状态为空，再读取本地已配置的 `PAAS_MCP_ACCESS_TOKEN`
  3. 若从环境读到值，先通过 `opc-state` 同步入状态，再执行 fallback
- 不在普通输出中回显 token 原文；只说明 token 来源于 `state` 或 `environment`
- 参考：
  - `skills/opc/skills/opc-pipeline-run/references/http-fallback.md`
  - `skills/opc/skills/opc-pipeline-run/references/mcp-setup.md`

## Required Inputs

至少需要以下之一来锁定目标流水线：

- `pipelineId`
- `app_id`
- 或能反查 `app_id` 的仓库/程序信息

触发运行还需要：

- `programBranch` 或 `programVersion`
- 如果流水线允许默认触发，则可无二者

## Steps

1. 先锁定目标流水线：
   - 有 `pipelineId` 直接使用
   - 有 `app_id` 则查流水线列表
   - 否则停止并要求补充
2. 决定执行通道：
   - 若 `cicd` MCP 可用，优先使用 MCP
   - 若 MCP 不可用，进入 HTTP fallback 判定：
     - 先读取 `opc-state` 的 `paas_mcp_access_token`
     - 若为空，再读取环境变量 `PAAS_MCP_ACCESS_TOKEN`
     - 若环境变量存在，调用 `opc-state` 将其写回状态
     - 若两者都不存在，停止并说明 fallback 不可用
3. 检查运行模式：
   - branch 模式：`programBranch`
   - version 模式：`programVersion`
4. 若同时出现 branch 和 version，立即停止并让用户二选一。
5. 校验分支类型与目标环境是否冲突。
6. 触发运行。
7. 立即回读 `pipeline_history_id` 和当前状态。
8. 按 `skills/opc/references/company-delivery-contract.md` 组织标准 handoff。
9. 输出触发结果、选择依据和下一步建议。

## Confirmation Rules

- prod / 正式 / 灰度相关触发必须显式确认
- 多条候选流水线无法唯一确定时，必须先问用户

## Failure Handling

- 无法锁定目标流水线：停止并询问
- 同时给了 branch 和 version：停止并说明冲突
- 缺少必要参数：停止并询问，不虚构
- 分支类型和环境冲突：停止并说明规范限制
- fallback 需要 token，但 `opc-state` 和环境变量都缺失：停止并说明 `PAAS_MCP_ACCESS_TOKEN` 不可用
- MCP 和 fallback 都不可用：停止并说明环境不可执行

## Outputs

- 触发结果：成功 / 失败 / 已提交待回读
- 运行信息：pipeline、history_id、模式、分支或版本、当前状态
- 通道信息：`cicd` MCP 或 HTTP fallback，以及 token 来源（`state` / `environment`）
- `delivery_kind=pipeline`
- `delivery_status`
- `evidence_id`（通常为 `pipeline_history_id`）
- `confirmation_required`
- `compliance_notes`
- 选择依据
- 下一步建议

## References

- HTTP fallback: `skills/opc/skills/opc-pipeline-run/references/http-fallback.md`
- MCP setup: `skills/opc/skills/opc-pipeline-run/references/mcp-setup.md`
- Evals: `skills/opc/skills/opc-pipeline-run/evals/evals.json`
