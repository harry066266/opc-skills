---
name: opc-reporter
version: 0.9.0
description: Reporting skill for OPC. Produces concise status, delivery, and risk reports.
triggers:
  - opc-reporter
  - report
  - 汇报输出
---

# opc-reporter

## When To Use

- 任一主流程结束时需要结构化汇报
- 需要把状态、结果、风险和下一步压缩成对外可读文本

## Required Inputs

- 当前执行结果
- `route_contract` 或缺失/降级原因
- `active_chain` 与实际执行顺序
- 风险与阻塞项
- 下一步建议
- 如有验证结论，包含 `verification_status` 与 `verification_records`
- 如有 YAPI 协同动作，包含 YAPI 证据摘要
- 如有 interface evidence probe，包含接口证据摘要、探测状态和剩余不确定项
- 如有公司交付动作，包含标准 company delivery handoff 字段

## Steps

1. 使用 `skills/opc/templates/report.md` 组织结果。
2. 先完成 human-readable report contract，再压缩表达。不得删除必须覆盖的语义块，但可按用户语言使用自然标题。
3. 明确区分：
   - 已验证结论
   - 未验证假设
   - 被阻断或未执行的计划项
4. `verification_status` 必须使用以下枚举之一：
   - `verified`：已运行验证并有证据
   - `not_run`：可验证但本次未运行
   - `blocked`：验证被依赖、权限、环境或信息阻断
   - `not_applicable`：当前任务没有可执行验证
5. 如果流程是 PRD 流，额外补充：
   - 当前文档类型（mixed PRD）
   - PM 审核结论
   - 关键假设
   - 剩余开放问题
6. 如果流程是 OpenSpec flow，额外补充：
   - `change-id`
   - capability
   - 已创建文件路径
   - 严格校验结果
7. 如果流程包含设计上下文，额外补充：
   - 设计上下文状态
   - `design/design-map.md` 路径
   - 是否因 Figma MCP 缺失而阻断
8. 如流程包含 YAPI 协同动作，按 `skills/opc/references/yapi-integration.md` 补充：
   - `yapi_action`
   - `yapi_target`
   - `yapi_status`
   - `yapi_interface_id`
   - `yapi_url`
   - `yapi_output_paths`
   - `yapi_open_issues`
   - `yapi_traceability`
   并显式区分：
   - 已完成的 YAPI 动作
   - 被阻断的 YAPI 动作
   - 已降级处理的 YAPI 动作
   - 仅计划未执行的 YAPI 动作
9. 如流程包含 interface evidence probe，额外在“证据”中补充：
   - 探测目标，例如 API 函数、接口路径、Controller 或业务关键词
   - 探测状态：已完成 / 阻塞 / 已降级 / 未运行
   - 已确认字段名或数据来源
   - 从假设升级为证据的结论
   - 仍未确认的字段、依赖或权限问题
10. 如流程包含公司交付 skill，按 `skills/opc/references/company-delivery-contract.md` 补充操作证据：
   - `delivery_kind`
   - `delivery_status`
   - `evidence_id`
   - `tool_route`
   - `compliance_notes`
11. 将最终摘要写入状态中的 `last_report`。

## Human-Readable Report Contract

最终答复 MUST cover 以下语义块，但可见标签必须使用人类可读描述。不要把内部字段名当作报告标签展示。

中文默认标签：

- 路由与范围
- 执行链路
- 设计上下文
- 实现摘要
- 评审结论
- 验证状态
- 阻塞项
- 风险与下一步
- 证据

English default labels:

- Route and Scope
- Execution Chain
- Design Context
- Implementation Summary
- Review Findings
- Verification Status
- Blockers
- Risks and Next Steps
- Evidence

字段填充规则：

- 路由与范围：覆盖 `intent`、`phase`、`primary_skill`、`post_chain`、`required_artifacts`、`required_confirmations`；如果没有完整 route contract，写明缺失字段与降级路径。
- 执行链路：列出真实执行过或明确跳过的 OPC skill 链路。跳过项必须标注原因。
- 设计上下文：设计输入已处理写“已就绪”，被依赖阻断写“阻塞”，无设计输入写“无设计输入”。
- 实现摘要：只写真实完成的交付、文件、命令、文档或决策；禁止把计划项写成已完成。
- 评审结论：写 reviewer / PM review / 自检结论；无发现写“无发现”，未执行评审写“未运行”并说明原因。
- 验证状态：必须区分“已验证 / 未运行 / 阻塞 / 不适用”，并附关键证据或未验证原因。
- 阻塞项：列出仍阻断交付的依赖、权限、信息或风险；无阻塞写“无”。
- 证据：如有 interface evidence probe，必须说明接口字段依据；探测失败时说明为什么仍是阻塞或降级，不能把未知字段写成已确认。

内部字段名可以用于 route contract、state 或 handoff payload，但最终报告的可见标签不得使用 `route_contract`、`active_chain`、`design_context_status`、`implementation_summary`、`review_findings`、`verification_status`、`blocked_items` 等下划线字段名。

禁止输出普通交付摘要替代 `opc-reporter` 报告。即使用户只要求“简单总结”，只要本轮由 `opc-harness` 路由，最终答复仍必须保留 human-readable report contract 的语义块。

## Failure Handling

- 结果信息不足：明确哪些部分未验证，而不是补写不存在的结论
- 缺少 human-readable report contract 输入：不得省略语义块；对应部分写“缺失”，并解释缺失来源、影响和恢复动作
- 无法写入状态文件：仍输出完整 human-readable report contract，并在“阻塞项”中披露状态写入失败

## Outputs

- 路由与范围
- 执行链路
- 设计上下文
- 实现摘要
- 评审结论
- 验证状态与关键证据摘要
- 阻塞项
- 风险与下一步
- YAPI 证据与执行状态（YAPI 流时必填）
- 接口证据探测结果（interface evidence probe 时必填）
- 假设与开放问题（PRD 流时必填）
- OpenSpec 变更元数据（OpenSpec 流时必填）
- 设计上下文元数据（设计流时必填）
- 公司交付证据与执行状态（交付流时必填）
