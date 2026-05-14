---
name: opc-yapi
version: 0.2.0
description: YAPI build-stage integration skill for OPC. Handles interface code generation, controller protocol analysis, and YAPI sync during研发阶段。
triggers:
  - opc-yapi
  - yapi
  - 接口协同
  - 接口生成
  - 接口同步
---

# opc-yapi

## When To Use

- 研发阶段任务明确涉及 YAPI 接口协同
- 前端需要从 YAPI 生成或更新接口代码
- 后端需要静态分析 Controller 协议
- 后端接口变更后需要同步回 YAPI
- build 前需要确认已有接口响应是否包含新增展示字段或真实字段名

不要用于：

- 泛化的文档平台巡检或平台管理
- 与研发无关的 YAPI 高级 Mock、服务管理、纯列表浏览场景

## Supported Modes

- `gen`
  - YAPI -> 本地前端 API 代码与类型
- `analyze`
  - 本地 Controller -> 结构化接口协议
- `sync`
  - 本地接口定义 -> YAPI

## Environment And Dependencies

- 首次操作前，必须先按 `skills/opc/skills/opc-yapi/commands/_shared/mcp-check.md` 检查 MCP 可用性：
  - 原生 MCP 可用：直接调用
  - 原生 MCP 不可用：通过 `skills/opc/skills/opc-yapi/scripts/yapi_mcp_http.py` 走 HTTP fallback
  - 首次进入 HTTP fallback 时，需提示用户把：
    - `Bash(python3 *yapi_mcp_http.py*)`
    - `Bash(python *yapi_mcp_http.py*)`
    加到 `settings.json` 的 `permissions.allow`
- 依赖检查由 `opc-tool-discovery` 先行完成，但 `opc-yapi` 仍以 `mcp-check.md` 作为执行真相来源
- 总体规则见：
  - `skills/opc/references/yapi-integration.md`

## Required Inputs

- 当前研发任务目标
- `gen` / `analyze` / `sync` 三者之一的目标模式
- 接口定位信息之一：
  - YAPI URL
  - `interface_id`
  - 关键词
  - `Controller#action`
- 本地项目路径与目标落点（如适用）
- 如果是 interface evidence probe，包含待确认展示字段、现有 API 函数 / 路径 / hook / type 线索

## Steps

1. 根据任务目标判断当前更适合 `gen`、`analyze` 还是 `sync`。
2. 先读取并遵循 `skills/opc/skills/opc-yapi/commands/_shared/mcp-check.md`。
3. 再确认 `opc-tool-discovery` 已经检查：
   - YAPI MCP 或 fallback 是否可用
   - token / credential 是否可用
   - runtime / script 是否可执行
4. 若为 `gen`：
   - 读取 `skills/opc/skills/opc-yapi/commands/gen.md`
   - 先定位 YAPI 接口
   - 扫描项目现有 API 组织方式
   - 生成或更新本地 API 函数、类型和必要注释
5. 若为 `analyze`：
   - 读取 `skills/opc/skills/opc-yapi/commands/analyze.md`
   - 静态解析目标 Controller / action
   - 如果是 interface evidence probe，也可从本地 API 函数、请求路径、YAPI 关键词、mock、type 或调用链定位响应字段证据
   - 输出结构化接口协议
6. 若为 `sync`：
   - 读取 `skills/opc/skills/opc-yapi/commands/sync.md`
   - 先基于本地接口定义生成同步计划
   - 同步前显式确认写入目标
   - 执行回写并回读校验结果
7. 产出统一 YAPI handoff 摘要，交给 `opc-builder`、`opc-reviewer` 或 `opc-reporter`。

## Failure Handling

- 定位信息不足：停止并要求补充
- MCP / fallback / token 不可用：停止并说明具体阻塞点
- 只完成 `analyze` 但无法安全 `sync`：保留分析结果，不伪造已同步
- 目标项目风格不明确：优先贴合现有结构，不自创新组织

## Outputs

- `yapi_action`
- `yapi_target`
- `yapi_status`
- `yapi_interface_id`（如有）
- `yapi_url`（如有）
- `yapi_output_paths`（如有）
- `yapi_open_issues`
- `yapi_traceability`

## References

- Scenario decision table and integration rules: `skills/opc/references/yapi-integration.md`
- MCP check: `skills/opc/skills/opc-yapi/commands/_shared/mcp-check.md`
- Gen: `skills/opc/skills/opc-yapi/commands/gen.md`
- Analyze: `skills/opc/skills/opc-yapi/commands/analyze.md`
- Sync: `skills/opc/skills/opc-yapi/commands/sync.md`
- HTTP fallback script: `skills/opc/skills/opc-yapi/scripts/yapi_mcp_http.py`
