# execution model

## Canonical flow

1. Read the user request and detect the dominant intent.
2. Use `skills/opc/references/trigger-priority.md` to resolve trigger conflicts.
3. Route through `opc-router` and produce a normalized route contract.
4. Update `skills/opc/state/state.json` through `opc-state`, including the active route, required artifacts, pending confirmations, and degradation metadata.
5. Execute the primary skill from the route contract.
6. Run required post-processing:
   - OpenSpec change flows end with `opc-reporter`
   - planning/proposal/research flows end with `opc-reporter`
   - PM/PRD flows end with `opc-pm-review` then `opc-reporter`
   - build flows end with `opc-reviewer` then `opc-reporter`
   - RCA flows end with `opc-reporter`
7. Persist artifact and evidence handoff metadata before entering the next stage.
8. If context or dependencies are missing, follow `skills/opc/references/dependency-policy.md`.
9. If the request contains multiple linked intents, preserve the remaining tasks as a future task graph even if only the first ready task executes now.

## Primary flows

### Intake flow

- `opc-context-intake`
- `opc-planner` if the user wants a plan after clarification
- `opc-reporter`

### OpenSpec change flow

- `opc-context-intake`
- `opc-design-context` when Figma or design images are present
- optional `opc-research`
- `opc-openspec-change`
- `opc-reporter`

Use playbook: `skills/opc/playbooks/draft-openspec-change.md`

### Proposal flow

- `opc-context-intake`
- `opc-planner`
- `opc-persona` with `editor`
- `opc-reviewer`
- `opc-reporter`

Use playbook: `skills/opc/playbooks/write-proposal.md`
Use this only when the user explicitly asks for a standalone proposal instead of the repository's default OpenSpec workflow.

### PM PRD flow

- `opc-context-intake`
- `opc-design-context` when Figma or design images are present
- optional `opc-research`
- `opc-persona` with `pm` or `editor`
- `opc-prd`
- `opc-pm-review`
- `opc-reporter`

Use playbook: `skills/opc/playbooks/draft-mixed-prd.md`

### Build flow

- `opc-router`
- `opc-design-context` when Figma or design images are present
- `opc-planner` if no confirmed plan exists
- optional `opc-yapi` when the task depends on interface generation, controller protocol analysis, or YAPI synchronization
- `opc-builder`
- optional company delivery skills:
  - `opc-branch-management`
  - `opc-git-commit-message`
- `opc-reviewer`
- `opc-reporter`

Use playbook: `skills/opc/playbooks/build-product.md`

### Launch flow

- `opc-ceo`
- `opc-router`
- `opc-tool-discovery`
- optional company delivery skill:
  - `opc-pipeline-run`
- `opc-reporter`

Use playbook: `skills/opc/playbooks/launch-project.md`

### RCA flow

- `opc-rca`
- `opc-memory` if reusable lessons should be captured
- `opc-reporter`

### Research flow

- `opc-research`
- `opc-reporter`

### Company review flow

- `opc-router`
- `opc-design-context` when Figma or design images are present
- `opc-reviewer`
- optional company delivery skill:
  - `opc-gitlab-mr`
- `opc-reporter`

## Required outputs

- The normalized route contract
- Any preserved task graph summary when the request contains multiple linked tasks
- The selected phase
- The active skill chain
- Any required template or playbook
- Any required artifacts and pending confirmations
- Any persona execution policy carried into downstream steps
- Any YAPI build evidence when the build flow used `opc-yapi`
- Any created OpenSpec change-id and capability if the flow generated a change bundle
- Any PM review decision if the flow produced a PRD
- Any design-context readiness and `design-map.md` path if design inputs were present
- A concise note when the flow degraded or recovered from missing state
