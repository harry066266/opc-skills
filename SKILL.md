---
name: opc-harness
version: 1.0.0
description: |
  OPC (One-Person Company) master harness skill. Routes requests into executable opc sub-skill flows, keeps state consistent, and degrades safely when dependencies or context are missing.
  一人公司（OPC）总控 skill。把请求路由到可执行的 opc 子 skill 流程，维护状态一致性，并在依赖或上下文缺失时安全降级。
triggers:
  - opc
  - one-person company
  - 一人公司
  - opc-harness
  - opc 总控
---

# opc-harness

> Language: respond in the same language as user.

`opc-harness` 是整个 OPC skill 包的入口协议。它负责意图识别、路由、状态同步、后置链路和降级说明，不直接替代子 skill 执行专业工作。

## When To Use

在以下场景使用：

- 用户希望以“一人公司”方式推进需求、提案、执行、评审、复盘或上线
- 用户请求同时涉及计划、执行、评审、汇报中的两个或更多阶段
- 你需要把模糊请求稳定映射到 `opc-*` 子 skill 链路

## Required Inputs

- 用户目标或问题
- 当前约束，至少包含时间、资源、范围中的一项
- 若已有计划、代码、事故记录或文稿，优先纳入上下文

如果存在会改变交付方向、验收标准、平台范围或设计取舍的未知项，先进入 `opc-context-intake`。不要因为“看起来可以实现”而跳过澄清；可实现性只解决工程路径，不等于需求已闭环。

## Execution Contract

`opc-harness` 先消费 route contract，再消费具体子 skill。标准循环如下：

1. 读取用户请求，先按 `skills/opc/references/clarification-gate.md` 做 clarification gate：
   - 先快速查看项目上下文、已有文档、设计输入和相邻代码，避免问本地已经能回答的问题。
   - 识别 `blocking_questions`、`default_assumptions` 和 `deferred_questions`。
   - 若存在 blocking question，必须进入 `opc-context-intake`，一次只问一个问题，优先给 2-4 个可选项。
   - 若只有可安全默认的开放点，可继续执行，但必须在 route contract 和最终报告中记录默认假设。
2. 若请求是 build-stage，按 `skills/opc/references/interface-evidence-probe.md` 做接口证据探测判断：
   - 如果已有接口链路但新增展示字段、响应字段名、数据来源、type 命名或 YAPI 定义不确定，不要只写“假设兼容”。
   - 能定位接口、API 函数、请求路径、Controller 或关键词时，把 `opc-yapi(analyze)` 作为 `opc-builder` 前的补充探测。
   - 探测目标是把字段名和数据来源从默认假设升级为“接口证据”；探测失败也必须留下 `blocked` / `degraded` 证据。
3. 按 `skills/opc/references/trigger-priority.md` 判断主意图。
4. 调用 `opc-router` 产出 normalized route contract，至少包含：
   - `intent`
   - `phase`
   - `primary_skill`
   - `active_chain`
   - `post_chain`
   - `required_artifacts`
   - `required_confirmations`
   - `degrade_path`
   - `clarification_status`
   - `blocking_questions`
   - `default_assumptions`
   - `deferred_questions`
   - `interface_probe_status`（build-stage 有接口不确定性时必填）
   - `interface_probe_target`（build-stage 有接口不确定性时必填）
5. 通过 `opc-state` 更新 `skills/opc/state/state.json`：
   - `goal`
   - `phase`
   - `active_skills`
   - `selected_persona`（如有）
   - `route_history`
   - `current_artifacts`
   - `pending_confirmations`
   - `dependency_status`
   - `handoff_payload`
   - `task_graph`（如用户请求天然包含多个 linked tasks）
   - `memory_refs`（如当前流读取或写入复用记忆）
   - `persona_policy`（如 persona 影响执行偏置）
   - `clarification_status`
   - `blocking_questions`
   - `default_assumptions`
   - `deferred_questions`
   - `interface_probe_status`
   - `interface_probe_target`
6. 如果 clarification gate 进入 `needs_answer`，停在 `opc-context-intake`，不要执行主 skill；用户回答后重新评估 route。
7. 如果 clarification gate 进入 `assumed_continue`，可以执行主 skill，但必须先用 1-3 句向用户公开关键默认假设。
8. 如果 interface evidence probe 进入 `required`，必须先执行 `opc-yapi(analyze)` 或记录其不可执行原因，再进入 `opc-builder`。
9. 执行主 skill。
10. 若 route contract 要求 artifact handoff，必须按 `skills/opc/references/artifact-contracts.md` 组织交接。
11. 执行后置链路：
   - OpenSpec 变更类流程必须接 `opc-reporter`
   - 规划、提案、调研类流程必须接 `opc-reporter`
   - PRD 类流程必须接 `opc-pm-review` 再接 `opc-reporter`
   - 构建类流程必须接 `opc-reviewer` 再接 `opc-reporter`
   - RCA 类流程必须接 `opc-reporter`
   - 公司交付类动作可按需接入 `opc-branch-management`、`opc-git-commit-message`、`opc-gitlab-mr`、`opc-pipeline-run`
12. 最终答复必须消费 `opc-reporter` 的 human-readable report contract。禁止用普通代码交付摘要、自由文本总结或“已完成/已验证”短句替代 `opc-reporter` 报告。
13. 在发送最终答复前执行 exit gate：
   - “路由与范围”已输出，或明确说明缺失与降级原因
   - “执行链路”已输出，且与实际执行链路一致
   - “设计上下文”已输出；无设计输入时写“无设计输入”
   - “实现摘要”已输出，且只包含真实执行内容
   - “评审结论”已输出；无问题时写“无发现”
   - “验证状态”已输出，且区分“已验证 / 未运行 / 阻塞 / 不适用”
   - “阻塞项”已输出；无阻塞时写“无”
   - 最终报告的可见标签不得使用 `route_contract`、`active_chain`、`design_context_status`、`implementation_summary`、`review_findings`、`verification_status`、`blocked_items` 等下划线字段名
14. 若 exit gate 任一字段缺失，必须先补齐 `opc-reporter` 报告，再结束当前回合。
15. 若存在 `required_confirmations`，在高风险动作前停止并等待确认。
16. 若当前请求包含多个连续阶段，可先保留 task graph，只执行第一个 `ready` task。
17. 若发生缺失依赖、缺失上下文或状态损坏，按 `skills/opc/references/dependency-policy.md` 和 `skills/opc/references/state-machine.md` 降级并显式说明。

## Routing Table

优先按以下顺序匹配：

1. 事故、失败、根因、复盘 -> `opc-rca`
2. PRD / 需求文档评审 -> `opc-pm-review`
3. PRD、需求文档、梳理需求、整理成研发可执行文档 -> `opc-context-intake` + `opc-persona(pm)` + `opc-prd`
4. 需求提案、spec proposal、change proposal、一般能力新增/修改需求 -> `opc-context-intake` + `opc-openspec-change`
5. 评审、审查、回归、审计 -> `opc-reviewer`
6. proposal、提案、方案、brief -> `opc-context-intake` + `opc-planner` + `opc-persona(editor)`
7. 开发、实现、执行、落地 -> `opc-builder`
8. 上线、发布、rollout -> `opc-ceo` + `opc-router` + `opc-tool-discovery`
9. 调研、比较、研究 -> `opc-research`
10. 其余模糊需求 -> `opc-context-intake`

详细规则见 `skills/opc/references/trigger-priority.md`。

若用户输入包含 Figma 或设计图片，任何 OpenSpec / PRD / build / review 流在进入主 skill 前都必须先经过 `opc-design-context`。

## Shared References

- 执行链路：`skills/opc/references/execution-model.md`
- 路由合同：`skills/opc/references/route-contract.md`
- artifact 合同：`skills/opc/references/artifact-contracts.md`
- 状态机：`skills/opc/references/state-machine.md`
- task graph：`skills/opc/references/task-graph.md`
- memory model：`skills/opc/references/memory-model.md`
- persona execution：`skills/opc/references/persona-execution.md`
- 触发优先级：`skills/opc/references/trigger-priority.md`
- 依赖策略：`skills/opc/references/dependency-policy.md`
- YAPI 集成：`skills/opc/references/yapi-integration.md`
- 公司交付技能：`skills/opc/references/company-delivery-skills.md`
- 公司交付合同：`skills/opc/references/company-delivery-contract.md`
- 设计上下文：`skills/opc/references/design-context.md`
- 澄清门禁：`skills/opc/references/clarification-gate.md`
- 接口证据探测：`skills/opc/references/interface-evidence-probe.md`

## Skill Registry

优先使用本地 skill。若缺失，则按依赖策略说明缺失，并可给出仓库地址：

| skill | responsibility | local path | optional install reference |
|---|---|---|---|
| opc-ceo | 目标优先级与上线取舍 | `skills/opc/skills/opc-ceo/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-planner | 任务拆解与计划 | `skills/opc/skills/opc-planner/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-router | 请求路由与阶段切换 | `skills/opc/skills/opc-router/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-state | 状态读写与恢复 | `skills/opc/skills/opc-state/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-context-intake | 背景信息采集 | `skills/opc/skills/opc-context-intake/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-design-context | Figma 与设计资产上下文准备 | `skills/opc/skills/opc-design-context/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-openspec-change | OpenSpec change bundle 生成 | `skills/opc/skills/opc-openspec-change/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-prd | 混合型 PRD 起草 | `skills/opc/skills/opc-prd/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-pm-review | PM 质量门与需求文档查缺补漏 | `skills/opc/skills/opc-pm-review/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-research | 资料调研与证据整理 | `skills/opc/skills/opc-research/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-yapi | 研发阶段 YAPI 接口协同 | `skills/opc/skills/opc-yapi/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-builder | 研发实施 | `skills/opc/skills/opc-builder/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-reviewer | 风险评审与回归检查 | `skills/opc/skills/opc-reviewer/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-reporter | 结构化汇报 | `skills/opc/skills/opc-reporter/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-persona | 角色选择 | `skills/opc/skills/opc-persona/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-trigger | 触发词管理 | `skills/opc/skills/opc-trigger/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-tool-discovery | 工具与依赖选择 | `skills/opc/skills/opc-tool-discovery/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-rca | 根因分析 | `skills/opc/skills/opc-rca/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |
| opc-memory | 经验沉淀 | `skills/opc/skills/opc-memory/SKILL.md` | `https://github.com/wangbinbin/stark-skills/tree/main/skills/opc` |

公司本地交付技能：

| skill | responsibility | local path |
|---|---|---|
| opc-branch-management | 公司 GitLab 远程分支操作 | `skills/opc/skills/opc-branch-management/SKILL.md` |
| opc-git-commit-message | 公司规范 commit message 与提交校验 | `skills/opc/skills/opc-git-commit-message/SKILL.md` |
| opc-gitlab-mr | 公司 GitLab MR 操作 | `skills/opc/skills/opc-gitlab-mr/SKILL.md` |
| opc-pipeline-run | 公司 CICD 流水线触发 | `skills/opc/skills/opc-pipeline-run/SKILL.md` |

## Playbooks

优先将场景映射到现成 playbook：

- 提案写作：`skills/opc/playbooks/write-proposal.md`
- OpenSpec 变更：`skills/opc/playbooks/draft-openspec-change.md`
- PRD 起草：`skills/opc/playbooks/draft-mixed-prd.md`
- 构建落地：`skills/opc/playbooks/build-product.md`
- 上线推进：`skills/opc/playbooks/launch-project.md`
- 公司交付：`skills/opc/playbooks/company-delivery.md`

Playbook 定义场景链路，协议定义执行规则，两者不要混用。

## Degrade Rules

- 子 skill 缺失：说明缺失项，给出仓库地址，并退化为模板驱动输出
- route contract 不完整：回退到 `opc-context-intake`，并在 `recovery_note` 说明缺失字段
- 信息不足：退回 `opc-context-intake`
- 状态文件缺失或损坏：按状态机恢复，并把恢复信息写入 `recovery_note`
- 外部依赖不可用：继续本地优先流程，不伪造外部结果

## Required Artifacts

- `skills/opc/state/state.json`
- `skills/opc/references/*.md`
- `skills/opc/personas/*.md`
- `skills/opc/templates/*.md`
- `skills/opc/playbooks/*.md`
