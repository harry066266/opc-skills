# artifact contracts

OPC 各阶段之间交接时，优先遵循以下 artifact contract，而不是只依赖自由文本描述。

## brief

来源：`opc-context-intake`

最低字段：

- 背景
- 目标
- 约束
- 成功标准
- `clarification_status`
- `blocking_questions`
- `default_assumptions`
- `deferred_questions`
- 关键风险
- 待确认问题

## plan

来源：`opc-planner`

最低字段：

- 目标与范围
- 非目标
- 任务分解
- 优先级
- 依赖与阻塞
- 验收标准

## review findings

来源：`opc-reviewer` 或 `opc-pm-review`

最低字段：

- findings
- severity
- verification_status
- residual_risks
- open_gaps

## report

来源：`opc-reporter`

最低字段：

- 路由与范围
- 执行链路
- 设计上下文
- 实现摘要
- 评审结论
- 验证状态
- 阻塞项

使用约束：

- 可见标签必须使用人类可读描述，不得直接展示 `route_contract`、`active_chain`、`design_context_status`、`implementation_summary`、`review_findings`、`verification_status`、`blocked_items` 等下划线字段名。
- 设计上下文无设计输入时写“无设计输入”。
- 评审结论无发现时写“无发现”，未执行评审时写“未运行”并说明原因。
- 验证状态必须区分“已验证 / 未运行 / 阻塞 / 不适用”。
- 阻塞项无阻塞时写“无”。

## design-map

来源：`opc-design-context`

最低字段：

- 设计来源
- 资产列表
- 设计摘要
- readiness 状态
- 消费范围

## openspec metadata

来源：`opc-openspec-change`

最低字段：

- `change-id`
- `capability`
- 相关文件路径
- 严格校验结果

## yapi evidence

来源：`opc-yapi`

最低字段：

- `yapi_action`
- `yapi_target`
- `yapi_status`
- `yapi_interface_id`
- `yapi_url`
- `yapi_output_paths`
- `yapi_open_issues`
- `yapi_traceability`

使用约束：

- `yapi_status` 必须明确区分 `succeeded` / `blocked` / `degraded` / `planned`
- 如果 `yapi_status` 不是 `succeeded`，下游不得把该动作描述成“已完成”
- `yapi_output_paths` 只包含真实生成、更新或分析到的落点

## interface evidence

来源：`opc-yapi(analyze)` 或 build-stage 降级探测

最低字段：

- `interface_probe_status`
- `interface_probe_target`
- 已定位的 API 函数、接口路径、YAPI URL、Controller 或业务关键词
- 已确认字段名、响应片段或本地 type 映射
- 字段依据来源，例如 YAPI、Controller、mock、type、调用链或本地 API wrapper
- 剩余不确定项和阻塞原因

使用约束：

- 如果 `interface_probe_status` 是 `required`，下游 `opc-builder` 必须先消费该证据或记录阻塞 / 降级原因。
- 如果探测失败，不得把目标响应字段描述为已确认。
- 如果 YAPI 不可用但本地调用链可分析，状态应为 `degraded`，并明确证据范围。
- 如果字段名从默认假设变为接口证据，报告必须说明依据来源。

## Handoff payload rules

- handoff payload 可以是 Markdown 摘要加最小结构化字段列表
- 下游 skill 必须优先消费 contract 中定义的字段
- 如果字段缺失但允许降级，必须在输出中披露缺失项
