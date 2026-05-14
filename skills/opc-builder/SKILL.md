---
name: opc-builder
version: 0.5.0
description: Build execution skill for OPC. Implements scoped tasks with minimal, verifiable changes.
triggers:
  - opc-builder
  - build task
  - 研发实施
---

# opc-builder

## When To Use

- 用户明确要求实现、修改、落地或交付某项任务
- 已有确认计划，或可以接受先补一个最小计划

## Required Inputs

- 已确认计划，或至少有明确目标与验收标准
- 任务边界
- 需要保留的约束
- 若请求包含 Figma，则必须已有 `design/design-map.md`

## Steps

1. 检查是否已有计划；若无，先退回 `opc-planner`。
2. 若当前 change 绑定了 Figma 设计，先读取 `design/design-map.md`，把它作为正式实现输入。
3. 把任务拆成最小可验证变更。
4. 若任务涉及接口研发或接口驱动展示，先按 `skills/opc/references/yapi-integration.md` 与 `skills/opc/references/interface-evidence-probe.md` 判断是否应插入 `opc-yapi`：
   - 前端接入已有接口、生成或更新本地 API 函数 / 类型：默认优先 `gen`
   - 前端 UI 改造已有接口链路，但新增展示字段、响应字段名或 type 命名不确定：默认优先 `analyze` 作为 interface evidence probe
   - 后端开发前需要确认 `Controller#action` 请求 / 响应协议：默认优先 `analyze`
   - 后端接口已变更，且任务要求同步或补齐 YAPI：默认优先 `analyze -> sync`
   - 仅做接口文档补齐、字段修正或写回：默认优先 `sync`
   - 仅评估是否可同步、暂不执行写入：使用 `analyze` 或 `sync(planned)`，不得伪报 `succeeded`
   - 若任务与接口定义、接口文档、前端 API 代码无关，则不要插入 `opc-yapi`
5. 在进入 `opc-yapi` 前，先确认 `opc-tool-discovery` 已给出 YAPI 依赖结论；若未检查，先补依赖探测。
6. 如果 `interface_probe_status=required`，必须先消费 `opc-yapi(analyze)` 或降级探测结果，再执行实现；不得把核心响应字段继续写成“假设兼容”。
7. 执行实现，并记录验证方式、测试结果和未验证项。
8. 如需公司 Git 交付动作，可调用：
   - `opc-branch-management`
   - `opc-git-commit-message`
9. 如发生 YAPI 协同动作，按 `skills/opc/references/yapi-integration.md` 记录 YAPI 证据摘要，并回填 `current_artifacts` 与 `handoff_payload`。
10. 如发生公司交付动作，按 `skills/opc/references/company-delivery-contract.md` 记录交付证据摘要。
11. 按 `skills/opc/references/artifact-contracts.md` 把结果、验证记录、YAPI 证据和交付证据交给 `opc-reviewer`。

## Failure Handling

- 计划缺失：要求先补计划
- 验收标准缺失：要求补充或显式声明默认验收标准
- 无法完成实现：输出阻塞项和建议下一步
- 进入公司交付高风险动作：先确认再执行
- 有 Figma 链接但缺少可用 `design/design-map.md`：阻断，要求先完成 `opc-design-context`
- interface evidence probe 应执行但无法定位接口目标：标记为 `blocked`，不要把字段名描述为已确认
- interface evidence probe 主路径不可用但可读取本地调用链 / 类型 / mock：标记为 `degraded`，并把可用证据和剩余不确定项交给 reporter
- YAPI 只完成分析或计划：必须标记为 `planned` 或按实际情况标记 `blocked` / `degraded`，不能写成已完成

## Outputs

- 变更结果
- 验证记录
- 未验证项摘要
- YAPI 证据摘要（如适用）
- 交付证据摘要（如适用）
- 待评审清单
