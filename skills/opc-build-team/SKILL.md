---
name: opc-build-team
version: 1.0.0
description: OPC Build Team 主入口。按 build-product 流程执行：需求澄清 → 规划 → 设计/YAPI（按需）→ 实现 → 评审 → 报告
triggers:
  - opc-build-team
  - build-team
  - opc-team
  - 构建团队
---

# opc-build-team

OPC Build Team 的主入口点，协调整个 build-product 流程。

## When To Use

- 用户请求完整的产品构建流程
- 需要从需求到交付的端到端支持
- 需要多阶段协作（intake → plan → design → build → review → report）

## Required Inputs

- 用户请求或需求描述
- 可选：设计文件（Figma URL 或图片）
- 可选：现有代码库上下文

## Workflow

本 skill 作为协调者，按以下流程执行：

### 0. 配置预检查（Preflight Check）
**自动执行**，在任何阶段前先运行 `opc-preflight-check`：
- 分析用户请求，确定依赖需求
- 检查必要的配置和工具
- 如有缺失，提供补全指引并等待用户确认
- 用户可选择：补全配置、降级执行或跳过检查

**检查项包括**：
- 基础环境（Git、Python、Node.js）
- 设计系统依赖（Figma MCP、design-map.md）
- YAPI 依赖（YAPI MCP、token、Python）
- Git 操作依赖（仓库、用户配置、远程仓库）
- 公司特定依赖（公司 Git skills）

### 1. 路由阶段（Router）
使用 `opc-router` 分析用户请求，产出 route contract：
- 识别主意图（build / prd / review / research 等）
- 确定需要的阶段和 skill 链
- 判断是否需要 Design 或 YAPI 阶段
- 产出执行计划

### 2. 需求澄清（IntakePlanner）
如果需要，使用 `opc-context-intake` 收集：
- 目标用户和场景
- 技术约束
- 交付预期
- 设计输入（如有）

### 3. 规划（IntakePlanner）
使用 `opc-planner` 制定：
- 技术方案
- 任务分解
- 风险识别

### 4. 设计上下文（DesignBridge）
如果 Router 判断需要，使用 `opc-design-context`：
- 读取 design/design-map.md
- 提取设计约束
- 为后续阶段提供设计上下文

### 5. 接口集成（InterfaceIntegrator）
如果 Router 标记需要 YAPI，使用 `opc-yapi`：
- **gen**: 从 YAPI 生成前端接口代码
- **analyze**: 分析后端 Controller 协议
- **sync**: 同步接口变更回 YAPI

### 6. 实现（Builder）
使用 `opc-builder` 执行：
- 编写功能代码
- 编写测试
- 可选：使用 `opc-branch-management` 和 `opc-git-commit-message`

### 7. 评审（Reviewer）
使用 `opc-reviewer` 进行：
- 代码审查
- 测试覆盖率检查
- 安全性检查
- 性能检查

### 8. 报告（Reporter）
使用 `opc-reporter` 产出：
- 交付总结
- 变更说明
- 部署指南（如需要）

## Execution Model

遵循 `references/execution-model.md` 和 `references/route-contract.md`：

1. **状态管理**: 使用 `opc-state` 追踪当前阶段
2. **契约传递**: 各阶段通过 route contract 交接
3. **降级处理**: 依赖缺失时按 degrade_path 处理
4. **回退机制**: Review 不通过时回退到 Build

## Decision Rules

### 何时需要 Design 阶段？
- ✅ 涉及 UI/UX 变更
- ✅ 需要遵循设计系统
- ❌ 纯后端逻辑

### 何时需要 YAPI 阶段？
- ✅ 新增 API 端点（gen）
- ✅ 修改现有 API（analyze + sync）
- ❌ 纯前端变更
- ❌ 内部函数重构

### Review 不通过如何处理？
1. 回退到 Build 阶段
2. Router 记录回退原因
3. Builder 修复问题后重新提交

## Usage Examples

### 示例 1：完整构建流程
```
用户: 实现用户登录功能
→ Router 分析 → 需要完整流程
→ IntakePlanner 澄清需求
→ IntakePlanner 制定计划
→ Builder 实现代码
→ Reviewer 评审
→ Reporter 生成报告
```

### 示例 2：带设计的构建
```
用户: 根据这个 Figma 实现新页面 [Figma URL]
→ Router 分析 → 需要 Design 阶段
→ IntakePlanner 澄清需求
→ DesignBridge 提取设计约束
→ Builder 实现（遵循设计）
→ Reviewer 评审
→ Reporter 生成报告
```

### 示例 3：带 YAPI 的构建
```
用户: 从 YAPI 生成订单列表接口
→ Router 分析 → 需要 YAPI(gen)
→ IntakePlanner 澄清需求
→ InterfaceIntegrator 生成接口代码
→ Builder 实现业务逻辑
→ Reviewer 评审
→ Reporter 生成报告
```

## Outputs

- Route contract（路由契约）
- Brief（需求简报）
- Plan（实现计划）
- Design constraints（设计约束，如适用）
- YAPI evidence（接口证据，如适用）
- Implementation code（实现代码）
- Review report（评审报告）
- Delivery report（交付报告）

## References

- Playbook: `playbooks/build-product.md`
- Route Contract: `references/route-contract.md`
- Execution Model: `references/execution-model.md`
- State Machine: `references/state-machine.md`

## Notes

- 本 skill 是协调者，不直接执行具体任务
- 所有具体工作由专门的 sub-skill 完成
- 通过 route contract 确保各阶段平滑交接
- 支持降级和回退机制
