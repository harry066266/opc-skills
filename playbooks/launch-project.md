# playbook: launch-project

Uses protocol:

- `skills/opc/references/execution-model.md`
- `skills/opc/references/dependency-policy.md`

## Step 1

通过 `opc-ceo` 确认上线目标、优先级和窗口期。

## Step 2

通过 `opc-router` 分配执行链路，并同步状态。

## Step 3

通过 `opc-tool-discovery` 校验可用工具与依赖 skill。如需要真实触发公司 CICD 流水线，则选择 `opc-pipeline-run`。

## Step 4

通过 `opc-reporter` 输出上线清单与后续跟踪项。
