# dependency policy

## Local-first policy

- Prefer repository-local files and already installed skills.
- Reference supporting skills by capability name first, path second.
- Use repository URLs only as optional install references.

## Missing dependency behavior

- If a dependency skill is optional, continue with a manual fallback using templates or playbooks.
- If a dependency skill is required for correctness, state that it is missing and explain what output can still be produced safely.
- Never point to placeholder domains.
- If a Figma URL is present, configured Figma MCP is a required dependency, not an optional one.

## Supported optional dependencies

- `brainstorming`
- `writing-plans`
- `issue-search`
- `skill-evaluation`

## Required design dependency when Figma is present

- A usable Figma MCP integration configured in the client

If a request includes a Figma URL and no usable Figma MCP tools are available, stop the workflow and tell the user to configure Figma MCP before continuing.

Optional install references:

- `https://github.com/wangbinbin/stark-skills/tree/main/skills`
- `https://github.com/vercel-labs/agent-skills`

## Company-local dependencies

- `skills/opc/skills/opc-branch-management/SKILL.md`
- `skills/opc/skills/opc-git-commit-message/SKILL.md`
- `skills/opc/skills/opc-gitlab-mr/SKILL.md`
- `skills/opc/skills/opc-pipeline-run/SKILL.md`

These are local operational skills, not public install targets. If one is missing, explain that the company-local capability is unavailable in this workspace and degrade to a manual checklist or report.

## Build-stage integration dependencies

- `skills/opc/skills/opc-yapi/SKILL.md`

If `opc-yapi` is unavailable or its runtime path is blocked, degrade to a manual interface implementation or interface change checklist, and explicitly state that YAPI traceability or sync did not run.
