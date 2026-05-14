# state machine

## State file

Canonical file: `skills/opc/state/state.json`

## Managed keys

- `goal`: current top-level objective
- `phase`: current phase in the workflow
- `selected_persona`: active persona, defaults to `pm`
- `active_skills`: ordered list of currently active skills
- `last_report`: latest summary or recovery note
- `recovery_note`: latest state recovery message, empty string when not needed
- `last_change_id`: latest OpenSpec change id, empty string when not applicable
- `last_capability`: latest OpenSpec capability target, empty string when not applicable
- `design_context_ready`: whether design context is ready for the current change
- `design_map_path`: latest design-map path, empty string when not applicable
- `paas_mcp_access_token`: cached HTTP fallback token for company pipeline triggering, empty string when not available
- `route_history`: ordered list of recent route summaries
- `current_artifacts`: active artifact summary for the current workflow
- `pending_confirmations`: ordered list of confirmations still required before execution may continue
- `dependency_status`: latest dependency and availability summary for the active route
- `handoff_payload`: structured payload handed from one skill to the next
- `execution_trace_id`: trace id for the current workflow, empty string when not set
- `task_graph`: preserved linked-task summary for multi-intent workflows
- `memory_refs`: latest memory summaries or reusable references for the active workflow
- `persona_policy`: structured persona execution policy for the active route

## Allowed phases

- `intake`
- `plan`
- `build`
- `review`
- `report`
- `improve`
- `change`

## Valid transitions

- `intake -> plan`
- `intake -> change`
- `plan -> build`
- `plan -> report`
- `change -> report`
- `build -> review`
- `review -> report`
- `report -> improve`
- `improve -> plan`

## Update rules

- When a new request starts, set `goal` to the current task summary.
- Before invoking a primary skill, set `phase` to the phase owned by that skill.
- Keep `active_skills` ordered by execution order, not by availability.
- When `opc-persona` selects a persona, update `selected_persona`.
- When `opc-openspec-change` creates a bundle, update `last_change_id` and `last_capability`.
- When `opc-design-context` prepares assets, update `design_context_ready` and `design_map_path`.
- When `opc-pipeline-run` discovers a configured `PAAS_MCP_ACCESS_TOKEN`, update `paas_mcp_access_token`.
- When `opc-router` produces a route contract, append a normalized summary to `route_history`.
- When a workflow produces or consumes artifacts, update `current_artifacts` and `handoff_payload`.
- When a route depends on checks or approvals, update `dependency_status` and `pending_confirmations`.
- When a request is decomposed into linked tasks, update `task_graph`.
- When persona selection affects route bias or risk posture, update `persona_policy`.
- When reusable memory is read or written, update `memory_refs`.
- After `opc-reporter`, store the final summary in `last_report`.

## Recovery rules

- If the file is missing, recreate it with defaults and set `recovery_note`.
- If `phase` is invalid, reset it to `intake` and set `recovery_note`.
- If `selected_persona` is not one of `architect`, `pm`, `growth`, `editor`, reset it to `pm`.
- If `active_skills` is not an array, replace it with `["opc-harness"]`.
- If `paas_mcp_access_token` is not a string, reset it to an empty string.
- If `route_history` is not an array, reset it to `[]`.
- If `current_artifacts` is not an object, reset it to `{}`.
- If `pending_confirmations` is not an array, reset it to `[]`.
- If `dependency_status` is not an object, reset it to `{}`.
- If `handoff_payload` is not an object, reset it to `{}`.
- If `execution_trace_id` is not a string, reset it to an empty string.
- If `task_graph` is not an array, reset it to `[]`.
- If `memory_refs` is not an array, reset it to `[]`.
- If `persona_policy` is not an object, reset it to `{}`.
