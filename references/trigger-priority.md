# trigger priority

## Priority order

Apply the first matching group and treat lower groups as secondary intent:

1. Incident / failure / outage / root cause / postmortem / 复盘 / 根因
2. PRD review / requirement review / PRD gap check / 需求评审 / PRD 评审
3. PRD / requirement doc / clarify requirements / product spec / 需求文档 / 梳理需求 / 需求说明
4. OpenSpec change / proposal bundle / change proposal / spec proposal / 变更提案 / 需求提案 / 新增能力 / 修改能力 / 支持某功能 / 优化某能力
5. Review / audit / verify / regression / quality / 评审 / 审查
6. Proposal / plan / write-up / brief / 提案 / 方案
7. Build / implement / execute / code / 开发 / 实施
8. Launch / publish / rollout / 上线 / 发布
9. Research / compare / investigate / 调研 / 对比
10. Otherwise treat as intake

## Tie-break rules

- If the user explicitly asks for code changes, build beats proposal.
- If a build-stage request explicitly mentions YAPI interface generation, controller protocol analysis, or syncing interface definitions back to YAPI, keep the dominant intent as build and treat YAPI as a required build-stage integration path rather than a separate top-level flow.
- If a build-stage request does not explicitly mention YAPI but has existing API/code clues and uncertain response fields or data source mapping, keep build as the dominant intent and insert `opc-yapi(analyze)` as an interface evidence probe before `opc-builder`.
- If the user asks to review a PRD or requirement document, PM review beats generic review.
- If the user explicitly asks for a PRD or engineering-ready requirement document, PRD beats proposal and build.
- If the user gives a general repository change request, OpenSpec change flow beats standalone proposal flow.
- If the user explicitly asks for a written proposal, proposal beats build.
- If the user asks to clarify a requirement before implementation, PRD beats build.
- If the user asks for both implementation and review, build first and require review afterward.
- If the user asks why something failed, RCA beats review.
- If the user asks for launch readiness, launch beats generic report.
- If the user asks to create proposal/spec/change files, OpenSpec change flow beats PRD flow.
- If the request includes a Figma URL or design images, insert design-context before the selected main flow.
- If the request has build verbs but unresolved product choices would change platform scope, interaction behavior, design fidelity, validation method, or release impact, run clarification gate before build.
- If the user explicitly asks for requirement clarification, assumption review, brainstorming, or design discussion, route to `opc-context-intake` before any build/proposal skill.

## Trigger hygiene

- Do not route on generic words like `report`, `review`, or `research` alone without context.
- Do not route to PRD on the word `需求` alone; require intent like “梳理/整理/写成文档/给研发”.
- Do not create a standalone YAPI top-level intent group for now; YAPI-related requests in this repository should be interpreted as build-stage modifiers unless the user is clearly asking only for documentation browsing or platform-only actions.
- In this repository, a generic “新增/修改/支持/优化某个能力” request should default to OpenSpec change flow unless the user explicitly asks for direct implementation or a PRD.
- Treat Figma URLs as a flow modifier, not a standalone end-state; they require design-context preparation before proposal, PRD, build, or review.
- Do not downgrade unknown response fields, type names, or data-source mappings to deferred questions when local/YAPI probing is possible before build.
- Prefer the user's verb phrase over isolated nouns.
- If intent is still ambiguous after applying the rules, start with `opc-context-intake`.
- Do not treat "enough to implement" as "clear enough to deliver"; use `assumed_continue` only when defaults are low-risk and explicitly recorded.
