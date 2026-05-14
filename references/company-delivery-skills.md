# company delivery skills

## Available local skills

- `skills/opc/skills/opc-branch-management/SKILL.md`
  - Capability: company GitLab remote branch operations
  - Phase fit: `build`, `improve`
  - Risk level: high for remote create / merge

- `skills/opc/skills/opc-git-commit-message/SKILL.md`
  - Capability: company-compliant commit message generation and validation
  - Phase fit: `build`
  - Risk level: high for real `git commit`

- `skills/opc/skills/opc-gitlab-mr/SKILL.md`
  - Capability: company GitLab MR read and write operations
  - Phase fit: `review`, `report`
  - Risk level: high for merge / close / approve / update

- `skills/opc/skills/opc-pipeline-run/SKILL.md`
  - Capability: company CICD pipeline trigger and immediate status readback
  - Phase fit: `report`, `improve`
  - Risk level: high for prod or gray release triggers

## Selection guidance

- Need remote branch operations -> `opc-branch-management`
- Need compliant commit preparation -> `opc-git-commit-message`
- Need MR-centric review or merge workflow -> `opc-gitlab-mr`
- Need CICD launch validation -> `opc-pipeline-run`

## Integration notes

- These skills remain environment-dependent and must not be assumed available.
- `opc-tool-discovery` should announce them explicitly when selected.
- `opc-reporter` should surface their outputs as operational evidence, not as generic narrative.
