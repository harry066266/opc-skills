# interface evidence probe

`interface evidence probe` 是 OPC build-stage 的轻量接口证据门禁。它用于处理“已有接口链路，但新增展示入口或字段来源不确定”的场景，避免把响应字段、type 命名或数据来源长期停留在默认假设里。

## Core rule

如果 build 任务满足以下条件，`opc-harness` 应在 `opc-builder` 前插入 `opc-yapi(analyze)`：

- 当前任务是前端 UI / 展示层改造、tab 新增、列表展示、详情展示或组件渲染改造。
- 代码里已有 API 函数、请求路径、service 方法、hook、query key、mock、schema、Controller 或关键词线索。
- 新增展示的数据字段、响应字段名、type 命名、YAPI 定义或数据来源不确定。
- 该不确定性会影响实现是否正确，而不仅是后续优化。

满足以上条件时，不应只把问题记录为 `deferred_questions` 或“假设兼容”；应先尝试把它升级为接口证据。

## Probe status

- `not_applicable`: 当前 build 与接口响应、字段或数据来源无关。
- `optional`: 存在接口线索，但不确定性不影响当前实现正确性。
- `required`: 字段或数据来源不确定会影响当前实现，必须在 build 前探测。
- `blocked`: 应探测但缺少接口定位、YAPI 依赖、权限或 token。
- `degraded`: YAPI 主路径不可用，但已用本地 API 函数、mock、类型、调用链或 Controller 静态分析形成替代证据。
- `succeeded`: 已完成探测并形成可交给 builder 的字段/来源证据。

## Probe targets

优先按以下顺序定位探测目标：

1. 用户给出的接口路径、YAPI URL 或 interface id。
2. 代码中已存在的 API 函数或 hook，例如 `getAISummary` / `getAllAISummary`。
3. 现有请求路径或 query key，例如 `/v1/aime/summary/{seoKey}`。
4. Controller / action 或 service 方法。
5. 业务关键词，例如 `Trade Ideas`、`tradeIdeaData`、`summaryList`。

## Handoff expectations

`opc-yapi(analyze)` 或降级探测必须向 `opc-builder` 交付：

- 已确认接口或本地调用链。
- 已确认响应里是否包含目标展示字段。
- 目标字段名、可选别名和命名差异。
- 当前实现应消费的本地类型或映射策略。
- 仍未确认的问题和原因。

## Build behavior

当 `interface_probe_status=required` 时：

- `active_chain` 应包含 `opc-yapi(analyze)`，并位于 `opc-builder` 之前。
- `required_artifacts` 应包含 `interface evidence` 或 `yapi evidence`。
- 如果探测成功，builder 必须优先使用证据字段，不得继续以“兼容假设”命名核心数据。
- 如果探测阻塞，builder 可以继续最小实现，但必须把字段映射写成显式降级策略，并在报告“阻塞项”中披露。

## Example

用户要求按 Figma 增加 `Summary / Trade Ideas` tab，代码中已有 `getAISummary`，但不确定 `/v1/aime/summary/{seoKey}` 响应是否包含 Trade Ideas 字段。

理想链路：

`opc-harness -> opc-design-context -> opc-yapi(analyze:interface-evidence-probe) -> opc-builder -> opc-reviewer -> opc-reporter`

探测目标：

- API 函数：`getAISummary`
- 路径：`/v1/aime/summary/{seoKey}`
- 待确认字段：`Trade Ideas` 响应字段名与本地 type 映射
