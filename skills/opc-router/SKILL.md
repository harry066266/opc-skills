---
name: opc-router
version: 0.8.0
description: Routing skill for OPC. Maps user intent to phases and sub-skills.
triggers:
  - opc-router
  - route request
  - 路由调度
---

# opc-router

## When To Use

- 需要把用户请求映射到阶段和 skill 链路
- 总控需要确定主 skill 与后置流程

## Required Inputs

- 用户原始请求
- 可选的当前状态

## Steps

1. 按 `skills/opc/references/trigger-priority.md` 判断主意图。
2. 如果请求包含 Figma 或设计图片，在任何主流程前都要插入 `opc-design-context`。
3. 如果请求属于 OpenSpec change / 需求提案流，映射到：
   - `opc-context-intake`
   - 可选 `opc-design-context`
   - 可选 `opc-research`
   - `opc-openspec-change`
   - `opc-reporter`
4. 如果请求属于 PRD review / 需求评审流，映射到：
   - 可选 `opc-design-context`
   - `opc-pm-review`
   - `opc-reporter`
5. 如果请求属于 PRD / 需求文档流，映射到：
   - `opc-context-intake`
   - 可选 `opc-design-context`
   - 可选 `opc-research`
   - `opc-persona`
   - `opc-prd`
   - `opc-pm-review`
   - `opc-reporter`
6. 如果请求明确属于构建或评审动作，且存在设计输入，确保后续链路消费 `opc-design-context` 的结果。
7. 如果请求属于 build-stage，且明确提到以下任一类 YAPI 研发动作：
   - 从 YAPI 生成或更新前端接口代码
   - 静态分析 Controller 接口协议
   - 将本地接口定义同步回 YAPI
   则在 build route 中把 `opc-yapi` 标记为 required build-stage integration，并把它放入：
   - `active_chain` 中 `opc-builder` 之前或与其并列的 build-stage integration 位置
   - `required_artifacts` 或 `handoff_payload` 中的 YAPI 证据槽位
   - `dependency_checks` 中的 YAPI MCP / fallback / token / runtime 检查项
   同时按默认场景路径细化 route：
   - 前端接口接入、生成或更新 API 函数 / 类型：`opc-yapi(gen) -> opc-builder`
   - 后端协议确认但暂不写回：`opc-yapi(analyze) -> opc-builder`
   - 后端接口变更并需要回写 YAPI：`opc-yapi(analyze) -> opc-builder -> opc-yapi(sync)`
   - 纯文档补齐或字段修正：`opc-builder` 可为空实现位，主动作走 `opc-yapi(sync)`
   - 只评估是否可同步：route 仍归 `build`，但 `handoff_payload.yapi_status` 只能是 `planned`
8. 如果请求属于 build-stage，虽然没有显式提到 YAPI，但出现以下信号，按 `skills/opc/references/interface-evidence-probe.md` 插入 `opc-yapi(analyze)`：
   - 已有 API 函数、请求路径、hook、query key、mock、type、Controller 或 service 线索
   - 新增 UI 展示、tab、列表、详情或组件渲染依赖接口响应字段
   - 响应字段名、type 命名、数据来源或后端定义不确定
   - 不确定性会影响当前实现正确性
   插入方式：
   - `active_chain` 中放在 `opc-builder` 之前
   - `required_artifacts` 加入 `interface evidence`
   - `handoff_payload.yapi_action` 设为 `analyze`
   - `interface_probe_status` 设为 `required`，除非依赖缺失则设为 `blocked` 或 `degraded`
   - `route_reason` 明确说明“用接口证据替代字段兼容假设”
9. 如果请求明确属于公司交付动作，映射到相应本地 skill：
   - 分支 -> `opc-branch-management`
   - commit -> `opc-git-commit-message`
   - MR -> `opc-gitlab-mr`
   - pipeline -> `opc-pipeline-run`
10. 按 `skills/opc/references/route-contract.md` 输出 normalized route contract，至少包含：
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
   - `interface_probe_status`
   - `interface_probe_target`
   - `playbook`（如有）
11. 如果当前请求天然包含多个 linked intents，按 `skills/opc/references/task-graph.md` 产出最小 task graph 摘要，并将第一个可执行 task 标记为 `ready`。
12. 如果 persona 会显著影响 route 偏置或风险判断，附带 `persona_policy` 摘要。
13. 如果当前 route 需要交接 artifacts，标注下游必须消费的 artifact contract。
14. 如果存在歧义，回退到 `opc-context-intake`。

## Failure Handling

- 多个意图冲突：选择优先级更高的主意图，并把次意图标记为后置链路
- 完全无法判断：进入 `intake`

## Outputs

- normalized route contract
- task graph 摘要（如适用）
- persona policy 摘要（如适用）
- 是否需要插入 `opc-yapi`（如适用）
- YAPI 默认场景路径（如适用）
- 是否需要 interface evidence probe（如适用）
- 当前阶段
- 目标子 skill
- 本地交付依赖（如有）
- 后置链路
- 选中的 playbook（如有）
- 降级路径
