# design context

## Purpose

Provide one shared protocol for Figma-backed design context across OpenSpec, PRD, build, and review flows.

## Detection

Treat any of the following as design-context input:

- Figma URLs containing `figma.com/file/` or `figma.com/design/`
- attached images
- explicit local image paths supplied by the user

If a Figma URL is present, Figma MCP is mandatory.

## Required flow

1. Resolve or create the current `change-id`.
2. Ensure the project-level `openspec/AGENTS.md` includes the Design Extension block aligned with `openspec-design`.
3. Discover the configured Figma MCP tools before calling them.
4. Ensure `openspec/changes/<change-id>/design/` exists.
5. Export Figma assets or copy image inputs into that directory.
6. Write `openspec/changes/<change-id>/design/design-map.md`.

## MCP discovery rule

- Never assume a fixed tool name.
- Always inspect the configured Figma MCP tool list first.
- Call only tools that actually exist and match the live schema.

## Canonical outputs

- `openspec/changes/<change-id>/design/`
- `openspec/changes/<change-id>/design/design-map.md`
- a design-context status summary containing:
  - whether Figma was detected
  - whether MCP export succeeded
  - which directory was prepared

## Hard-stop rule

- If a Figma URL is present and no usable Figma MCP tools are available, stop the workflow.
- If Figma export fails before any assets are produced, stop the workflow.
- In either case, explicitly tell the user to configure or fix Figma MCP before continuing.

## Downstream consumption

- `opc-openspec-change` uses `design/` and `design-map.md` as proposal inputs.
- `opc-prd` uses `design-map.md` as product-definition evidence.
- `opc-builder` uses `design-map.md` as implementation input.
- `opc-reviewer` uses `design-map.md` as review baseline.
