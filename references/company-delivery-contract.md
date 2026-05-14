# company delivery contract

公司交付类 skill 在被 `opc-harness` 编排时，统一按以下 handoff contract 回填结果，供 `opc-state`、`opc-reviewer`、`opc-reporter` 消费。

## Shared output fields

- `delivery_kind`: `branch` / `commit` / `mr` / `pipeline`
- `operation`: 具体动作，例如 `create`、`merge`、`approve`、`run`
- `tool_route`: `mcp` / `http-fallback` / `local-script`
- `target_ref`: 目标对象，例如 branch 名、MR IID、pipelineId
- `delivery_status`: `planned` / `blocked` / `succeeded` / `failed`
- `evidence_id`: 关键证据标识，例如 branch 名、commit sha、MR URL、pipeline_history_id
- `confirmation_required`: 是否需要额外确认
- `degrade_note`: 主路径不可用时采用的降级说明
- `compliance_notes`: 规范、权限、环境或风险说明

## Optional fields by delivery kind

### branch

- `repo`
- `source_ref`
- `target_branch`

### commit

- `commit_message`
- `commit_sha`
- `jira_ticket`

### mr

- `mr_iid`
- `mr_url`
- `mr_state`

### pipeline

- `pipeline_id`
- `pipeline_history_id`
- `run_mode`
- `run_status`

## Confirmation rules

- destructive 或高风险动作必须把 `confirmation_required` 置为 `true`
- 未经确认不得把 `delivery_status` 标为 `succeeded`

## Evidence rules

- 如果动作未真正执行，`evidence_id` 必须为空，且 `delivery_status` 不能伪装成成功
- `opc-reporter` 只应汇报真实执行过的交付证据
