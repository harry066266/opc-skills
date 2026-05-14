# route contract

`opc-harness`、`opc-router`、`opc-state` 以及下游 `opc-*` skill 在交接时，统一使用以下 route contract 语义。

## Required fields

- `intent`: 当前主意图，例如 `change`、`prd`、`build`、`review`、`launch`、`research`、`rca`
- `phase`: 当前阶段，必须符合 `state-machine.md` 的允许值
- `primary_skill`: 当前主执行 skill
- `active_chain`: 按执行顺序排列的 skill 链
- `post_chain`: 主 skill 后必须继续执行的 skill 链
- `required_artifacts`: 当前链路依赖的 artifacts
- `required_confirmations`: 当前链路进入高风险动作前需要满足的确认项
- `degrade_path`: 主路径不可用时允许采用的降级路径
- `clarification_status`: `clear` / `needs_answer` / `assumed_continue` / `deferred`
- `blocking_questions`: 必须先回答才可进入主链路的问题
- `default_assumptions`: 本轮带着继续执行的默认假设
- `deferred_questions`: 可延后到后续阶段或 report 的开放问题
- `interface_probe_status`: build-stage 接口证据探测状态，取值见 `interface-evidence-probe.md`
- `interface_probe_target`: build-stage 接口证据探测目标，如接口路径、API 函数、Controller 或业务关键词

## Optional fields

- `selected_persona`: 当前 route 绑定的 persona
- `playbook`: 当前 route 采用的 playbook
- `dependency_checks`: 需要显式检查的依赖
- `handoff_payload`: 需要传给下游 skill 的结构化摘要
- `route_reason`: 解释为什么命中此 route

## Execution rules

1. `opc-router` 负责先产出 route contract，再交给 `opc-harness`。
2. `opc-harness` 必须先把 route contract 的关键字段写入 `opc-state`，再执行下游 skill。
3. `active_chain` 表示完整主链路；`post_chain` 是 `primary_skill` 完成后仍必须执行的链路。
4. 如果某个 `required_artifact` 缺失，且 `degrade_path` 不能安全覆盖，流程必须停止。
5. 如果 `clarification_status` 是 `needs_answer`，`primary_skill` 必须是 `opc-context-intake`，且流程不得进入实现或写入型主 skill。
6. 如果 `clarification_status` 是 `assumed_continue`，必须在执行前公开 `default_assumptions`，并在 `opc-reporter` 中复述。
7. 如果 `interface_probe_status` 是 `required`，`active_chain` 必须在 `opc-builder` 前包含 `opc-yapi(analyze)`；除非 `interface_probe_status` 被标记为 `blocked` 或 `degraded` 并说明原因。
8. 如果存在 `required_confirmations`，流程在真正执行高风险动作前必须停下并等待确认。

## Example

```json
{
  "intent": "build",
  "phase": "build",
  "primary_skill": "opc-builder",
  "active_chain": [
    "opc-context-intake",
    "opc-planner",
    "opc-builder",
    "opc-reviewer",
    "opc-reporter"
  ],
  "post_chain": [
    "opc-reviewer",
    "opc-reporter"
  ],
  "required_artifacts": [
    "brief",
    "plan"
  ],
  "required_confirmations": [],
  "degrade_path": [
    "fallback-to-intake-if-plan-missing"
  ],
  "clarification_status": "assumed_continue",
  "blocking_questions": [],
  "default_assumptions": [
    "Only update the explicitly mentioned component and preserve existing responsive behavior."
  ],
  "deferred_questions": [
    "Whether H5/App variants need follow-up coverage."
  ],
  "interface_probe_status": "not_applicable",
  "interface_probe_target": "",
  "selected_persona": "pm",
  "playbook": "skills/opc/playbooks/build-product.md"
}
```

## Example: interface evidence probe route

```json
{
  "intent": "build",
  "phase": "build",
  "primary_skill": "opc-builder",
  "active_chain": [
    "opc-design-context",
    "opc-yapi(analyze)",
    "opc-builder",
    "opc-reviewer",
    "opc-reporter"
  ],
  "post_chain": [
    "opc-reviewer",
    "opc-reporter"
  ],
  "required_artifacts": [
    "design-map",
    "interface evidence"
  ],
  "required_confirmations": [],
  "degrade_path": [
    "fallback-to-local-api-call-chain-analysis-if-yapi-unavailable"
  ],
  "clarification_status": "assumed_continue",
  "blocking_questions": [],
  "default_assumptions": [
    "Preserve existing API function and response wrapper unless probe evidence says otherwise."
  ],
  "deferred_questions": [],
  "interface_probe_status": "required",
  "interface_probe_target": "getAISummary / /v1/aime/summary/{seoKey} / Trade Ideas",
  "dependency_checks": [
    "yapi-native-mcp",
    "yapi-http-fallback",
    "yapi-token",
    "python-runtime"
  ],
  "handoff_payload": {
    "yapi_action": "analyze",
    "yapi_target": "/v1/aime/summary/{seoKey}",
    "yapi_status": "planned",
    "yapi_traceability": "Probe whether response contains Trade Ideas and confirm field names before UI build."
  },
  "route_reason": "Existing API path exists, but new Trade Ideas display field/source is uncertain."
}
```

## Example: YAPI build route

```json
{
  "intent": "build",
  "phase": "build",
  "primary_skill": "opc-builder",
  "active_chain": [
    "opc-context-intake",
    "opc-planner",
    "opc-yapi",
    "opc-builder",
    "opc-reviewer",
    "opc-reporter"
  ],
  "post_chain": [
    "opc-reviewer",
    "opc-reporter"
  ],
  "required_artifacts": [
    "brief",
    "plan",
    "yapi evidence"
  ],
  "required_confirmations": [],
  "degrade_path": [
    "fallback-to-manual-api-implementation-if-yapi-unavailable"
  ],
  "playbook": "skills/opc/playbooks/build-product.md",
  "dependency_checks": [
    "yapi-native-mcp",
    "yapi-http-fallback",
    "yapi-token",
    "python-runtime"
  ],
  "handoff_payload": {
    "yapi_action": "gen",
    "yapi_target": "GET /api/order/list",
    "yapi_status": "planned",
    "yapi_traceability": "Build route requires YAPI-backed API generation before implementation."
  },
  "route_reason": "User requested frontend API generation from existing YAPI interface."
}
```

对后端接口变更场景，可把 `active_chain` 细化为：

- `opc-context-intake -> opc-planner -> opc-yapi(analyze) -> opc-builder -> opc-yapi(sync) -> opc-reviewer -> opc-reporter`

对纯文档补齐场景，可把 `opc-builder` 视为可选空实现位，但 route 仍归 `build`，以保持研发链路和 reviewer / reporter 证据模型一致。
