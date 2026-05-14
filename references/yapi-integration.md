# yapi integration

`opc-yapi` 是 OPC 在研发阶段的接口协同能力层，吸收了现有 YAPI 工作流中最贴近 build-stage 的三类能力：

- `gen`
- `analyze`
- `sync`

同时保留原 `ths-yapi` 的最关键执行骨架：

- `commands/_shared/mcp-check.md`
- `commands/gen.md`
- `commands/analyze.md`
- `commands/sync.md`
- `scripts/yapi_mcp_http.py`

## When to insert in build flow

### `gen`

在以下场景插入：

- 前端需要从现有 YAPI 接口文档生成或更新本地 API 函数和类型
- 研发任务明确要求“接入接口”“生成接口代码”“从 YAPI 生成 TS 类型”
- 执行时读取：`skills/opc/skills/opc-yapi/commands/gen.md`

### `analyze`

在以下场景插入：

- 后端开发需要先确认 Controller 请求 / 响应协议
- 后续 `sync` 需要以本地静态协议为输入
- 前端 build 已有接口调用链，但新增展示字段、响应字段名、type 命名或数据来源不确定，需要在实现前形成接口证据
- 执行时读取：`skills/opc/skills/opc-yapi/commands/analyze.md`

### `analyze` as interface evidence probe

即使用户没有显式提到 YAPI，只要 build 任务涉及已有接口链路且字段来源不确定，也应考虑插入轻量 `analyze`：

- 例如已有 `getAISummary` / `getAllAISummary`，但不确定响应是否包含 `Trade Ideas`。
- 例如已知请求路径 `/v1/aime/summary/{seoKey}`，但不确定后端字段名或本地 type 映射。
- 例如 UI 要新增 tab / 展示入口，但新增数据并非纯前端派生。

该模式的目标不是生成接口代码，而是把 builder 的核心字段依据从“假设兼容”变成“接口证据”。如果 YAPI 不可用，可降级为本地 API 函数、mock、类型、Controller 或调用链静态分析，但状态必须标为 `degraded`，不能写成 `succeeded`。

### `sync`

在以下场景插入：

- 本地 Controller 接口定义已经变更，需要回写到 YAPI
- 团队要求代码与 YAPI 文档保持同步
- 执行时读取：`skills/opc/skills/opc-yapi/commands/sync.md`

## Dependency checks

`opc-tool-discovery` 在选择 `opc-yapi` 前，至少应检查：

- 原生 YAPI MCP 是否可用
- HTTP fallback 是否可用
- token / credential 是否存在
- Python runtime 与必要脚本是否可执行

但真正进入执行前，`opc-yapi` 仍必须按以下本地文件再次核实：

- `skills/opc/skills/opc-yapi/commands/_shared/mcp-check.md`

这是 `opc-yapi` 的 MCP / fallback 真相来源。

## MCP and fallback source of truth

首次进入任何 YAPI 动作前：

1. 先读 `commands/_shared/mcp-check.md`
2. 原生 MCP 可用则直接使用
3. 原生 MCP 不可用则走：
   - `skills/opc/skills/opc-yapi/scripts/yapi_mcp_http.py`
4. 首次降级时，提示用户在 `settings.json` 中允许：
   - `Bash(python3 *yapi_mcp_http.py*)`
   - `Bash(python *yapi_mcp_http.py*)`

## Degrade rules

- `gen` 不可执行：退化为手工实现接口代码，并在报告中明确缺失 YAPI 溯源
- `analyze` 不可执行：退化为基于用户提供信息的最小协议说明，并标记不确定项
- `sync` 不可执行：保留本地接口变更摘要，明确“未回写 YAPI”

## Handoff summary

`opc-yapi` 的最小 handoff 摘要字段：

- `yapi_action`
- `yapi_target`
- `yapi_status`
- `yapi_interface_id`
- `yapi_url`
- `yapi_output_paths`
- `yapi_open_issues`
- `yapi_traceability`

## Handoff field meaning

- `yapi_action`
  - `gen` / `analyze` / `sync`
- `yapi_target`
  - 当前动作针对的接口、Controller 或同步目标
- `yapi_status`
  - `succeeded` / `blocked` / `degraded` / `planned`
- `yapi_interface_id`
  - 已定位到的 YAPI interface id；无则留空
- `yapi_url`
  - 可追溯的 YAPI 接口 URL；无则留空
- `yapi_output_paths`
  - 本地生成、更新或读取的文件路径列表
- `yapi_open_issues`
  - 未确认项、缺失依赖、待人工确认点
- `yapi_traceability`
  - 本地实现与 YAPI 之间的对应说明，例如接口来源、Controller#action、service id 或同步目标

## Handoff examples

### Example: `gen`

```json
{
  "yapi_action": "gen",
  "yapi_target": "GET /api/order/list",
  "yapi_status": "succeeded",
  "yapi_interface_id": "42315",
  "yapi_url": "http://yapi.example/service/330111/interface/api/42315",
  "yapi_output_paths": [
    "src/api/order.ts",
    "src/api/types/order.ts"
  ],
  "yapi_open_issues": [],
  "yapi_traceability": "Generated from YAPI interface 42315 and aligned to local request wrapper."
}
```

### Example: `analyze`

```json
{
  "yapi_action": "analyze",
  "yapi_target": "OrderController#createOrder",
  "yapi_status": "succeeded",
  "yapi_interface_id": "",
  "yapi_url": "",
  "yapi_output_paths": [
    "trace://OrderController#createOrder"
  ],
  "yapi_open_issues": [
    "Response wrapper inferred from code path but not runtime-verified."
  ],
  "yapi_traceability": "Analyzed local controller protocol for later sync."
}
```

### Example: `sync`

```json
{
  "yapi_action": "sync",
  "yapi_target": "POST /api/order/create",
  "yapi_status": "blocked",
  "yapi_interface_id": "",
  "yapi_url": "",
  "yapi_output_paths": [],
  "yapi_open_issues": [
    "Missing writable YAPI target confirmation.",
    "MCP unavailable and fallback token not configured."
  ],
  "yapi_traceability": "Sync plan generated, write not executed."
}
```

## Reviewer / Reporter usage

- `opc-reviewer` 应判断 YAPI 动作是否真正完成，不能仅因产生了计划就视为成功
- `opc-reporter` 应区分：
  - `succeeded`: 真正完成的 YAPI 动作
  - `blocked`: 因依赖、权限、确认缺失而未执行
  - `degraded`: 已走手工降级路径
  - `planned`: 仅完成规划，未执行

## Build-stage usage rule

- `opc-yapi` 是 build-stage 可选增强能力，不是所有研发任务都必须插入
- 如果研发任务与接口定义、接口文档、前端 API 代码无关，不应强制进入 `opc-yapi`
- 如果研发任务虽是前端 UI 改造，但新增展示字段依赖已有接口响应，且响应字段或 type 命名不确定，应把 `opc-yapi(analyze)` 作为 build 前证据探测，而不是仅记录为 deferred question

## Scenario decision table

| 研发场景 | 推荐模式 | 前置条件 | 典型输出 | 成功状态要求 | 常见降级 |
|---|---|---|---|---|---|
| 前端接入已有接口，需要生成或更新本地 API 代码 | `gen` | 能定位 YAPI 接口；项目 API 组织方式可识别 | API 函数、类型文件、YAPI 溯源链接 | 真实生成或更新了本地文件，且路径可回溯 | 无法调用 YAPI 时退化为手工实现接口代码，并明确缺失溯源 |
| 前端已有旧接口代码，需要与 YAPI 文档重新对齐 | `gen` | 能定位现有接口与目标文件 | 更新后的 API 函数 / 类型、差异说明 | 已完成文件更新，且接口来源明确 | 保留改造计划，标记 `planned` 或 `degraded` |
| 后端开发前先确认 Controller 协议 | `analyze` | 能定位 `Controller#action` 或等价目标 | 结构化接口协议、trace 结果 | 已输出结构化协议，关键字段可用于下游消费 | 无法静态分析时输出最小协议说明并标记不确定项 |
| 前端 UI 改造已有接口链路，但新增展示字段或 type 命名不确定 | `analyze` | 能定位 API 函数、接口路径、YAPI URL、Controller 或业务关键词 | 字段存在性、字段名、响应片段、调用链证据 | 已形成可被 builder 消费的接口证据 | YAPI 不可用时降级为本地调用链 / 类型 / mock 分析，并标记 `degraded` |
| 后端接口变更后，需要同步回 YAPI | `analyze -> sync` | 先能分析本地协议，再能确认 YAPI 写入目标 | 同步计划、回写结果、interface_id / URL | 只有真正完成回写和回读校验后，才能标记 `succeeded` | 若只能分析不能写回，则 `analyze=succeeded`、`sync=blocked` |
| 只有文档补齐或字段修正，需要更新 YAPI | `sync` | 已有足够的本地或 spec 协议来源；写入目标可确认 | 同步计划、回写结果、待确认项 | 必须真正执行写入；仅出计划时只能是 `planned` | 无权限或缺 token 时保留计划并标记 `blocked` |
| 只想评估能否同步，但暂不执行写入 | `analyze` 或 `sync(planned)` | 至少能识别本地协议来源或写入目标 | 可执行性判断、同步计划 | 不允许直接标记 `succeeded` | 维持 `planned`，等待人工确认 |
| YAPI 依赖缺失，但任务必须继续 | 视任务退化到手工流程 | 需要明确缺失的 MCP、token、Python 或审批项 | 手工实现说明或接口变更清单 | 只能标记 `degraded`，不能伪装成完成 | 在报告中显式说明未走 YAPI 主路径 |

## Status decision rules

- `succeeded`
  - 动作真实执行完成，并产出可回溯结果
- `blocked`
  - 因权限、依赖、确认或目标不明确而无法执行
- `degraded`
  - 主路径不可用，但已执行明确的手工替代路径
- `planned`
  - 仅完成计划、分析或待执行准备，尚未真正动作

## Mode selection shortcuts

- 用户说“从 YAPI 生成接口代码 / 类型” -> 优先 `gen`
- 用户说“看看这个 Controller 的请求响应结构” -> 优先 `analyze`
- 用户没说 YAPI，但 build 中出现“已有接口 + 新展示字段/响应字段不确定” -> 优先 `analyze` 作为 interface evidence probe
- 用户说“把这个接口同步到 YAPI / 更新接口文档” -> 优先 `sync`
- 用户说“后端接口改了，顺便同步文档” -> 优先 `analyze -> sync`
- 用户只想“先看能不能同步” -> `analyze` 或 `sync(planned)`，不要直接写入
