# clarification gate

`opc-harness` 在路由到实现、提案、PRD、评审或上线前，必须先判断是否需要需求澄清。目标不是拖慢执行，而是防止把产品/交付假设伪装成工程默认值。

## Inspiration

本门禁吸收 `superpowers/skills/brainstorming` 的做法：先理解项目上下文，问题一次问一个，优先使用多选问题；不要因为任务看起来简单就跳过设计/澄清；在进入实现前至少呈现关键假设或方案并获得足够确认。

## Status values

- `clear`: 输入、上下文和验收标准足够，直接进入主链路。
- `needs_answer`: 存在会改变交付方向的阻塞问题，必须停在 `opc-context-intake`。
- `assumed_continue`: 存在开放问题，但可用低风险默认假设继续；必须公开默认假设。
- `deferred`: 开放问题不影响本阶段，可放到后续阶段或 report。

## Blocking questions

以下未知项只要会影响交付结果，就必须进入 `needs_answer`：

- 目标用户、目标平台或发布范围不明，例如 Web / H5 / App 是否都要覆盖。
- 核心交互或业务规则不明，例如 tab 是否只切换列表，还是还要展开详情。
- 验收标准不明，例如是否要求视觉验收、OpenSpec strict validate、自动化测试或人工截图。
- 设计约束冲突，例如按 Figma 固定宽度实现，还是保留现有响应式布局。
- 数据、权限、接口或发布动作可能产生不可逆影响。
- 用户明确要求“先澄清”“先讨论”“先出方案”“不要直接改”。

## Safe assumptions

以下未知项可进入 `assumed_continue`，前提是先公开默认假设，并在最终报告的“路由与范围”或“阻塞项”中记录：

- 不改变既有 API、响应式逻辑、权限模型或数据结构。
- 只对用户明确点名的文件、组件、平台或页面做最小变更。
- 文案沿用当前项目已有 i18n / 命名风格。
- 视觉实现优先匹配现有设计系统；无法确认的细节按相邻组件处理。
- 验证优先运行本地可用的轻量检查；不可用时标记 `not_run`。

## Question protocol

- 每次只问一个问题；不要一次抛出长问题清单。
- 优先给 2-4 个互斥选项，并标出推荐项；必要时允许用户补充其他答案。
- 问题必须聚焦会影响下一步执行的最高风险未知项。
- 在视觉问题上，先判断“用户看图是否比读文字更容易理解”。如果是，可以建议使用设计图、截图或浏览器预览辅助；如果不是，保持文本澄清。
- 如果用户已经给出足够答案，停止继续追问，转入 route。

## Context-first rule

提问前先检查本地可得信息：

- 仓库结构、README、OpenSpec、现有 PRD / plan / design-map。
- 相关组件、相邻实现、测试和配置。
- 用户提供的 Figma / 图片 / 文件路径。

不要询问可以从当前上下文或代码中直接确认的问题；只询问仍会改变决策的未知项。

## Route contract fields

`opc-router` 或 `opc-harness` 产出的 route contract 必须包含：

- `clarification_status`
- `blocking_questions`
- `default_assumptions`
- `deferred_questions`

当 `clarification_status=needs_answer` 时，`primary_skill` 应为 `opc-context-intake`，主执行链路不得进入 `opc-builder`、`opc-openspec-change` 或其他落地 skill。
