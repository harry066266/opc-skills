# playbook: build-product

Uses protocol:

- `skills/opc/references/execution-model.md`
- `skills/opc/references/state-machine.md`

## Step 1

使用 `opc-context-intake` 明确目标用户、场景、约束。

## Step 2

使用 `opc-planner` 拆解阶段目标和任务，并把 phase 推进到 `plan`。

## Step 3

如果当前 change 包含 Figma 或设计图片，先运行 `opc-design-context`，确保 `design/design-map.md` 已就绪。

## Step 4

如当前研发任务涉及接口生成、Controller 协议分析或 YAPI 文档同步，先通过 `opc-tool-discovery` 判断 `opc-yapi` 是否可用，并按默认场景路径插入 `opc-yapi`：

- 前端接口接入 / 类型生成：优先 `gen`
- 后端协议确认：优先 `analyze`
- 后端接口变更并回写文档：优先 `analyze -> sync`
- 纯文档补齐或字段修正：优先 `sync`

## Step 5

使用 `opc-builder` 推进实现，把 phase 推进到 `build`。如涉及公司 Git 交付动作，可串联 `opc-branch-management` 与 `opc-git-commit-message`。随后由 `opc-reviewer` 做质量检查并推进到 `review`。

## Step 6

使用 `opc-reporter` 输出结果并推进到 `report`，必要时 `opc-rca` 进入 `improve`。
