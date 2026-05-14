# gen — 从 YAPI 生成前端代码

## 何时使用

用户提供 YAPI 接口 URL / 接口 ID / 接口关键词，要求"接入/生成/更新"前端接口代码。

## 输入

- **必填**：
  - 接口定位方式：`接口URL` / `interface_id` / `关键词(title_key/path_key)`
  - 目标项目中 API 放置位置（若不确定：先扫描项目现状再决定）
- **可选**：
  - 字段命名格式：`hump`（推荐 TS）/ `underline` / `original`
  - 期望的函数命名风格：`reqXxx` / `apiXxx` / `getXxx`
  - 是否需要"就地改业务调用方"

## 步骤

### 1) 定位接口 + 拉取文档

按 `_shared/locate-interface.md` 中的通用流程，从用户输入中提取 `interface_id`，然后调用 `yapi_get_interface_info` 拉取接口详情。

### 2) 贴合项目现有代码结构

必须先扫描项目，确认：

- **请求封装**：axios / fetch / 自研 `request`（以及签名：`request.get/post`、是否自动解包 `data`）
- **API 模块组织**：按域拆文件（`modules`）/ 按页面拆 / 按服务拆
- **类型组织**：`src/types` / `src/api/types` / 与 API 同文件
- **命名约定**：函数/类型/文件名风格

### 3) 生成类型（TS 项目）

约定（可按项目风格调整）：

- **请求参数**：`XxxParams` / `XxxRequest`
- **响应体**：`XxxResponse` / `XxxRes`
- **列表项**：`XxxItem`
- **字段**：与 `format_type` 保持一致（推荐 `hump` → `camelCase`）

### 4) 生成 API 函数

硬性要求（团队通用）：

- **必须有 JSDoc**：一句话描述接口作用
- **必须包含 `@see`**：指向 YAPI URL（或至少包含 `interface_id` 的可追溯信息）
- **HTTP 方法与路径**：严格来自文档

示例（模板，需按项目 request 封装调整）：

```ts
/**
 * 获取XXX列表
 * @see http://yapi.myhexin.com/yapi/service/<service-id>/interface/api/<interface-id>
 */
export function reqGetXxxList(params: GetXxxListParams) {
  return request.get<GetXxxListResponse>('/api/xxx/list', { params });
}
```

### 5)（可选）更新业务调用方

当用户要求"接入到页面/组件"时：

- 更新调用参数（含默认值、可选字段）
- 更新响应解构与类型
- 保持既有错误处理/空态/加载态逻辑一致

## 输出

- **TypeScript 项目**：类型定义 + API 函数（带泛型、JSDoc、`@see`）+ （可选）调用方更新
- **JavaScript 项目**：API 函数（保留 JSDoc 与 `@see`）+ （可选）调用方更新

## OPC Integration

执行完成后，`opc-yapi` / `opc-builder` 应至少回填：

- `current_artifacts`
  - `yapi_generated_files`: 写入或更新的 API / type 文件路径
- `handoff_payload`
  - `yapi_action=gen`
  - `yapi_target`
  - `yapi_status`
  - `yapi_interface_id`
  - `yapi_url`
  - `yapi_output_paths`
  - `yapi_traceability`

交给 `opc-reviewer` 时，review 重点包括：

- 生成代码是否贴合项目现有 request 封装
- 输出文件是否真实存在
- `@see` 和 YAPI 溯源是否完整

## 边界与兜底

- **找不到接口**：改用 `yapi_get_interface_list` 通过 `title_key/path_key` 搜索；仍不行则让用户提供接口 URL/ID。
- **项目不是 TS**：跳过类型文件，仅保留 JSDoc 与 `@see`。
- **项目风格不明确**：先以现有项目最常见的 API 文件为模板，不要自创新结构。

## 成功输出示例

收尾给用户的消息应包含：写入文件路径 + 新增/修改的导出符号 + YAPI 溯源链接。

```text
✅ 已生成接口代码

文件改动
- src/api/trade.ts            +1 函数
- src/api/types/trade.ts      +2 类型

新增导出
- type GetBlockLinkageParams
- type GetBlockLinkageResponse
- function reqGetBlockLinkage(params)

YAPI 溯源
- http://yapi.myhexin.com/yapi/service/330111/interface/api/42315

后续可选：
- 让我把 src/views/Block.vue 里现有的旧调用切到这个新函数？
```

不要只回 "已生成"，要列出**改了哪些文件、新增哪些符号、对应 yapi URL**，方便用户 review。
