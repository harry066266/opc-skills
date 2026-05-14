# persona execution

persona 不只是输出语气约束，还可以影响 route 决策、风险偏好和交付策略。

## Supported personas

- `architect`
- `pm`
- `growth`
- `editor`

## Execution policy hooks

### architect

- 更关注架构一致性、依赖边界、长期维护成本
- 对高耦合或隐式手工步骤更敏感

### pm

- 更关注范围、优先级、里程碑和验收标准
- 默认用于 intake、plan、PRD 类流

### growth

- 更关注实验速度、指标反馈和 rollout 节奏
- 在 launch / experiment 类流中可影响优先级排序

### editor

- 更关注信息清晰度、对外表达、结构化输出
- 在 proposal、report、PRD polish 场景中可叠加

## State contract

persona 执行上下文至少包含：

- `selected_persona`
- `persona_policy`
- `persona_reason`

## Compatibility rule

当前阶段 persona 主要影响决策偏置和交付表达，不要求立刻改变所有下游 skill 的完整逻辑。
