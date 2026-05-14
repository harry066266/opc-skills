---
name: opc-design-context
version: 0.0.1
description: Shared design-context preparation skill for OPC. Detects Figma or image inputs, updates OpenSpec design instructions, exports assets, and prepares design-map.md for downstream flows.
triggers:
  - opc-design-context
  - figma context
  - design context
  - 设计上下文
---

# opc-design-context

## When To Use

- 用户请求中包含 Figma 链接或设计图片
- OpenSpec、PRD、build、review 需要共享同一份设计输入
- 当前 change 需要生成或消费 `design/design-map.md`

## Required Inputs

- 用户提供的 Figma URL、图片或本地图片路径
- 当前 `change-id`，若尚未确定则至少要有可生成 change-id 的需求上下文
- 项目级 `openspec/AGENTS.md`

## Steps

1. 按 `skills/opc/references/design-context.md` 检测是否存在 Figma 或图片输入。
2. 检查并自动更新项目级 `openspec/AGENTS.md`：
   - 若缺少 Design Extension，则按 `openspec-design` 的 anchor 规则插入
   - 若已有 Design Extension，则刷新到最新兼容版本
3. 如果存在 Figma URL：
   - 先发现当前已配置的 Figma MCP tools
   - 按实际 schema 调用，不假设固定工具名
   - 没有可用工具就直接阻断，并提示优先配置 Figma MCP
4. 确保 `openspec/changes/<change-id>/design/` 存在。
5. 导出或拷贝设计资产到该目录。
6. 生成 `design/design-map.md`，列出资产和设计摘要。
7. 将设计目录和 `design-map.md` 路径移交给后续 skill。

## Failure Handling

- 没有设计输入：输出“no design context”，允许后续正常走非设计流
- 有 Figma URL 但没有可用 Figma MCP：阻断，并要求先配置 Figma MCP
- Figma 导出失败：阻断，不允许 proposal / PRD / build / review 继续完成
- 只有图片没有 Figma：可继续，仅基于图片生成设计上下文

## Outputs

- 设计上下文状态：ready / skipped / blocked
- `design/` 目录路径
- `design/design-map.md` 路径
- 设计资产清单
