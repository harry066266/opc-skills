# analyze — 静态解析 Java Controller 接口协议

## 何时使用

用户要"解析Controller"、"分析接口协议"、"查看Controller的请求响应结构"，或作为 `sync` 子命令的前置步骤自动触发。

## 输入

- MODULE：模块标识
- CONTROLLER：控制器名（定位类）
- ACTION：方法名或唯一映射标识

## 约束

- 仅做协议级静态分析；不提供重构/优化/评价。
- 仅依赖代码和注解，不假设特定框架行为。

## 步骤

### 工作循环（Plan → Act → Reflect → Repeat）

1) Plan：明确本轮目标（如定位类、方法、DTO、响应包装/异常映射），列出要用的工具与范围，并规划顺序。
2) Act：按计划依次调用工具，记录文件/行号和关键注解或字段摘要。
3) Reflect：小结已确认的协议要素，评估缺口（如包装类、错误结构、校验约束），决定是否继续下一轮计划。

在 `trace.steps[]` 中记录每轮的 phase、plan、actions（工具/目标/收获）、reflection。

### 分析要点

按 `_shared/controller-mapping.md` 中的完整提取规则执行：

- **路由提取**（§1）：按类级→方法级注解顺序合并得出 http_method 与完整 path；记录类全名、方法名、consumes/produces、summary/tags（如有）；保留别名路由。
- **请求参数提取**（§2）：按 5 步有序提取（路由注解→方法参数→框架绑定注解→DTO 展开→校验注解），确定每个参数的 name/type/required/default/desc/binding。
- **响应提取**（§3）：确认返回类型、包装类与 data 类型；若有统一结果类，列出主要字段；标出常见状态码及触发条件；捕捉异常映射/错误结构。**不要止步于方法签名**——若项目使用响应重写，必须追踪包装逻辑。
- 若 controller 有 @SupportBodyRewrite：生成 resp 时包一层 {status_code,status_msg,data}。
- 响应包装检测的完整规则见 `_shared/response-wrapper.md`（含 ResponseBodyAdvice、@IgnoreBodyRewrite、不确定时标暂定等）。

## 输出

仅 JSON，对应输入的 module/controller/action：

```json
{
  "module": "{{MODULE}}",
  "controller": "{{CONTROLLER}}",
  "action": "{{ACTION}}",
  "endpoint": {
    "http_method": "",
    "path": "",
    "class_name": "",
    "method_name": "",
    "consumes": [],
    "produces": [],
    "summary": "",
    "tags": []
  },
  "request": {
    "path_params": [],
    "query_params": [],
    "headers": [],
    "body": {
      "java_type": "",
      "fields": []
    }
  },
  "response": {
    "java_type": "",
    "wrapper": "",
    "data_type": "",
    "fields": [],
    "status_codes": [],
    "error_structure": {
      "java_type": "",
      "fields": []
    }
  },
  "trace": {
    "steps": []
  }
}
```

## OPC Integration

执行完成后，`opc-yapi` / `opc-builder` 应至少回填：

- `current_artifacts`
  - `yapi_analysis_targets`: 已分析的 `Controller#action`
- `handoff_payload`
  - `yapi_action=analyze`
  - `yapi_target`
  - `yapi_status`
  - `yapi_output_paths`
  - `yapi_open_issues`
  - `yapi_traceability`

如果该分析结果将作为后续 `sync` 输入，应在 `handoff_payload` 中明确：

- 分析来源是本地代码还是 spec-only
- 是否存在响应包装、状态码、分类归属等未确认项

## 成功输出示例

输出**只能是 JSON**，不允许夹杂自然语言说明。下面是一个真实片段（已脱敏）：

```json
{
  "module": "charge-trade",
  "controller": "OrderController",
  "action": "createOrder",
  "endpoint": {
    "http_method": "POST",
    "path": "/api/order/create",
    "class_name": "com.ths.charge.trade.controller.OrderController",
    "method_name": "createOrder",
    "consumes": ["application/json"],
    "produces": ["application/json"],
    "summary": "下单",
    "tags": ["交易"]
  },
  "request": {
    "path_params": [],
    "query_params": [],
    "headers": [{"name": "X-Trace-Id", "type": "string", "required": "0"}],
    "body": {
      "java_type": "com.ths.charge.trade.dto.CreateOrderReq",
      "fields": [
        {"name": "symbol", "type": "string",  "required": "1", "desc": "证券代码"},
        {"name": "price",  "type": "number",  "required": "1", "desc": "委托价"},
        {"name": "qty",    "type": "integer", "required": "1", "desc": "委托数量"}
      ]
    }
  },
  "response": {
    "java_type": "com.ths.common.Result<com.ths.charge.trade.dto.OrderResp>",
    "wrapper": "Result<T> = {code, data, msg}",
    "data_type": "OrderResp",
    "fields": [
      {"name": "orderId", "type": "string",  "desc": "订单 ID"},
      {"name": "status",  "type": "integer", "desc": "状态：0=待成交, 1=已成交, 2=已撤"}
    ],
    "status_codes": [
      {"code": 0,    "desc": "成功"},
      {"code": 1001, "desc": "余额不足（BizException 映射）"}
    ],
    "error_structure": {
      "java_type": "com.ths.common.Result",
      "fields": [{"name": "code"}, {"name": "msg"}]
    }
  },
  "trace": {
    "steps": [
      {"phase": "plan",   "plan": "定位 OrderController#createOrder"},
      {"phase": "act",    "actions": ["Glob OrderController.java", "Read 行 42-78"]},
      {"phase": "reflect","reflection": "已确认包装类 Result，下一步抓 BizException 映射"}
    ]
  }
}
```

调用方（通常是 `sync`）依赖 JSON 结构完整。**任何 markdown 包裹、注释、前后说明都会破坏下游解析**。
