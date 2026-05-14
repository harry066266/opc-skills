# sync — 将本地接口定义回写到 YAPI

## 何时使用

后端接口有变更，需要将本地 Java Controller 接口定义同步（新增/更新）到 YAPI 平台。

## 前置依赖

- 内部依赖 `analyze` 子命令（`commands/analyze.md`）提取本地接口协议

## 步骤

Copy this checklist and track your progress:

```
Sync Progress:
- [ ] Step 1: 收集待同步接口具体协议
- [ ] Step 2: 获取现有接口列表
- [ ] Step 3: 比对并生成计划
- [ ] Step 4: 确认同步计划
- [ ] Step 5: 执行同步
- [ ] Step 6: 确认 yapi 数据同步正确
- [ ] Step 7: 伴随质量检测
```

### Step 1: 收集待同步接口协议

按 `analyze` 子命令（`commands/analyze.md`）的流程，从用户指定的接口/controller 提取结构化 JSON，包含：

- `endpoint`：http_method、path、summary、tags
- `request`：path_params、query_params、headers、body（含 fields）
- `response`：wrapper、data_type、fields、status_codes

**输入解析**：从用户消息中提取 `analyze` 子命令所需的三个参数：

- `CONTROLLER`：类名（如 `BlockLinkageController`）
- `ACTION`：方法名（如 `getBlockLinkage`）
- `MODULE`：模块标识；若用户未提供，通过 `Glob("**/XxxController.java")` 搜索文件路径，从目录结构推断模块名

> **Spec-only 降级**：若仓库无 Controller 实现代码但有已批准的 API spec，可使用 spec 作为协议来源。此时：
> - 明确标注接口定义来源为 spec 而非运行时验证
> - 推荐 YAPI 状态设为 `undone`
> - schema 标记为暂定（详见 `_shared/pitfalls.md` #9, #10）

常见用户输入格式及解析方式：

| 用户输入 | CONTROLLER | ACTION | MODULE |
|---|---|---|---|
| `XxxController#methodName` | `XxxController` | `methodName` | Glob 推断 |
| `POST /api/xxx/list` | 通过 path 反查 Controller | 通过 path 反查 method | Glob 推断 |
| `模块A的XxxController所有接口` | `XxxController` | `*`（全部方法） | `模块A` |

> 字段到 `yapi_set_interface` 的完整转换规则见 `_shared/protocol-to-yapi-mapping.md`。

### Step 2: 获取现有接口列表和 service_id

- 获取 `service_id`（`yapi_set_interface` 的 `mcp_sid` 参数）：
  1. 若用户提供了 YAPI 服务 URL（如 `/yapi/service/330111/interface/api`）：直接提取 `mcp_sid=330111`，作为权威写入目标
  2. 若用户提供了 `program_name`：调用 `yapi_get_service_identifier` 获取
     - **恰好一个匹配**：该 `service_id` 即为权威写入目标
     - **多个匹配**：停止，向用户展示匹配列表，不猜测目标
     - **无匹配**：停止，告知用户未找到对应服务
  3. 若未提供：从项目配置文件（如 `pom.xml` 的 `artifactId`、`application.yml` 的 `spring.application.name`、`bootstrap.properties` 等）推断 `program_name`，再按上述规则调用获取
  4. 若以上均无法确定：不传 `mcp_sid`，使用 yapi_token 默认解析的 service_id

> **discovery vs write targeting**：`program_name` 用于发现和验证，`mcp_sid` 才是写入目标。通过 `program_name` 读取接口不能证明默认写入目标是什么。
>
> **写入安全**：不传 mcp_sid 时，服务端可能使用 token 绑定的默认服务，写入可能落入错误项目。当用户已提供 YAPI URL 或可解析的 `program_name` 时，**禁止使用隐式 token 默认目标**。详见 `_shared/pitfalls.md` #11。
- 拉取 YAPI 接口清单（含 path/method/id/catid 等），用于 Step 3 比对

### Step 3: 比对并生成计划

**默认立场**：代码路由为权威来源，除非用户明确声明 YAPI 或 API spec 为准。

用 path+method 匹配 YAPI：命中则标记更新；未命中标记新增。

比对规则详见 `_shared/controller-mapping.md` §4（匹配键）、§5（分类选择）、§6（别名路由），以及 `_shared/pitfalls.md` #6（分类漂移）、#8（别名路由漏计）。

### Step 4: 确认同步计划

写入 YAPI 前，必须展示完整计划并等待用户明确确认。审计和比对可以立即执行，但创建/更新必须在用户确认后才能执行。

计划应包含：

```
同步目标
- program_name: ...
- mcp_sid: ...（写入目标）
- 比对依据: 代码路由 vs YAPI

待新增接口
- [method] path — title (cat_name: ...)

待更新接口
- [method] path — title (id: xxx, 变更项: ...)

不确定项
- 分类归属不明: ...
- 响应包装未确认: ... → 参考 _shared/response-wrapper.md
- 推断 schema 不完整: ... → 标记为暂定
- 实现状态未验证: ... → 设为 undone

项目特殊注意
- (如有影响同步安全的项目特定问题)
```

### Step 5: 执行同步

按 `_shared/protocol-to-yapi-mapping.md` 中的规则，将协议 JSON 转换为 `yapi_set_interface` 参数后调用：

- **新增**：传 `path`、`title`、`method`、`protocol`、`desc`、`status`、`cat_name`（或 `catid`）、`mcp_sid`，不传 `id`
- **更新**：传 `id`（Step 3 匹配到的已有接口 ID），沿用原 catid，不新建分组
- **通用必填字段**（MCP 工具要求）：
  - `protocol`：默认 `"http"`
  - `desc`：接口描述，推荐 `endpoint.summary`，可附加 `class_name#method_name` 便于溯源
  - `status`：接口状态，合法值 `undone` / `testing` / `pre_production` / `done` / `abandon`；有实现代码默认 `"done"`，spec-only 默认 `"undone"`，其他状态按用户/项目约定填写
  - `mcp_sid`：服务标识 ID，类型为 `number`（不是字符串）
  - `res_body` 为 JSON Schema 时，**所有字段必须带 `description`**
- **通用**：
  - `req_body_other` / `res_body` 支持 JSON Schema Draft 04 的 **对象或字符串**（MCP 工具两种类型均接受，推荐直接传对象）
  - `required` 字段为字符串 `"1"`（必填）/ `"0"`（非必填），协议 JSON 已统一格式，直传即可
  - `default` 字段必须为 string 类型
  - 若 `code_list` 为空：不硬编码默认值，优先从代码（统一结果类、异常处理）或项目文档中提取；无法确定时向用户确认（详见 `_shared/protocol-to-yapi-mapping.md` 状态码映射）

### Step 6: 确认数据同步正确

**先检查 Step 5 的写入响应**：

- 若 `yapi_set_interface` 返回 401/403/权限不足类错误（详见 `_shared/pitfalls.md` #15）：**立即停止**，明确报告 `service_id=X (program=Y) 写入被拒绝，原因：权限不足`，**不要**进入 Step 7。批量同步时该接口标记 `🔒 无权限`，继续下一接口；最终汇总必须列出被拒数量。
- 若返回非 2xx 但非权限类（如 5xx / 网络异常）：报告原始错误，不要假装写入成功，不要进入 Step 7。

写入响应正常后，使用 `yapi_get_interface_info` 查询写入的接口，确认以下字段与计划一致：
- method、path
- category（分类）
- request/response schema
- **service_id 和 program_name**（确认写入落在正确服务）
- 记录返回的 interface_id

如有不匹配，**明确报告差异**而非静默继续。

若写入落入错误服务：
- 明确报告 service_id 不匹配
- 保留返回的 `interface_id`（后续清理需要）
- 不假设当前 MCP 暴露了删除接口的工具；清理可能需要其他路径（如 YAPI 管理后台手动删除）

如有异常返回 Step 3 重新生成计划。

### Step 7: 伴随质量检测

对 Step 6 确认写入成功的每个接口，按 `_shared/audit-rules.md` 的"伴随模式（场景 B）"执行检测并输出。复用 Step 6 已拉取的详情数据（`format_type=original`），不额外发起 MCP 调用。

## 限制

- 仅访问当前仓库内文件。
- 不运行/生成代码，仅解析协议文件或静态定义。
- 默认不修改未选中的接口。

## OPC Integration

执行完成后，`opc-yapi` / `opc-builder` 应至少回填：

- `current_artifacts`
  - `yapi_sync_targets`: 已计划或已同步的接口列表
- `handoff_payload`
  - `yapi_action=sync`
  - `yapi_target`
  - `yapi_status`
  - `yapi_interface_id`
  - `yapi_url`
  - `yapi_output_paths`
  - `yapi_open_issues`
  - `yapi_traceability`

状态约束：

- 只有真正完成写入并回读校验后，`yapi_status` 才能标记为 `succeeded`
- 如果只生成同步计划，必须标记为 `planned`
- 若缺权限、缺 token、缺确认或写入失败，必须标记为 `blocked`
- 若采用手工替代路径，必须标记为 `degraded`

## 相关参考

- `_shared/pitfalls.md` — 易错点 #6(分类漂移)、#9(spec-only)、#10(推断schema)、#11(mcp_sid安全)、#12(命名漂移)
- `_shared/response-wrapper.md` — 响应包装检测规则
- `_shared/conventions.md` — 命名漂移、Spring 默认假设

## 成功输出示例

### Step 4 同步计划（等待用户确认）

```text
同步目标
- program_name: charge-yapi
- mcp_sid: 330111  ← 写入目标
- 比对依据: 代码路由 (OrderController) vs YAPI

待新增 (1)
- [POST] /api/order/cancel — 撤单 (cat_name: 交易)

待更新 (2)
- [POST] /api/order/create — 下单 (id: 42301, 变更: req_body 新增 source 字段)
- [GET]  /api/order/list   — 订单列表 (id: 42302, 变更: res_body schema 字段补描述)

不确定项
- 响应包装未确认：/api/order/list 是否过 ResponseBodyAdvice → 参考 _shared/response-wrapper.md
- 分类归属：撤单接口暂归"交易"，与下单接口同分类，是否正确？

请回复"确认"或指出修改点。
```

### Step 6 写入后回执

```text
✅ 同步完成 3/3

| action | id    | method | path                | category | service_id |
|--------|-------|--------|---------------------|----------|------------|
| create | 42399 | POST   | /api/order/cancel   | 交易     | 330111 ✓   |
| update | 42301 | POST   | /api/order/create   | 交易     | 330111 ✓   |
| update | 42302 | GET    | /api/order/list     | 交易     | 330111 ✓   |

伴随质量检测：
- 42399: 88 分（缺响应字段描述 ×3，详见 audit）
- 42301: 95 分
- 42302: 92 分
```

未通过项**必须显式列出**（"3/3 全部成功"也要明确写明分母），不允许只发 "同步完成" 就收尾。
