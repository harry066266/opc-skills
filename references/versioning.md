# versioning

## Scope

This policy applies to:

- `skills/opc/SKILL.md`
- every `skills/opc/skills/opc-*/SKILL.md`

## Baseline

- Initial version for the current opc suite: `0.0.1`

## Required rule

- Every opc skill MUST declare `version` in frontmatter.
- Every modification to an opc skill MUST increment that skill's version.

## Bump guidance

- Patch:
  - wording cleanup
  - example updates
  - path/reference fixes
  - non-behavioral clarifications
- Minor:
  - route changes
  - step changes
  - dependency changes
  - failure handling changes
  - new outputs or confirmation rules
  - adding a new workflow such as PM/PRD orchestration
  - changing the default front-stage route to OpenSpec bundle generation
  - adding shared design-context enforcement or Figma-backed routing
- Major:
  - incompatible trigger changes
  - incompatible responsibility changes
  - breaking execution-contract changes

## Current operating rule

- Bump only the skill files that were actually modified.
- Do not force the whole opc suite to stay on the same version unless a future policy explicitly requires it.
