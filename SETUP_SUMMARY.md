# OPC Build Team - 完整配置总结

## 系统概览

OPC Build Team 已成功配置为 Claude Code Skills 系统，包含 24 个专门的 skills 和完整的流程文档。

## 配置完成清单

### ✅ 核心组件
- [x] 主入口 skill: `opc-build-team`
- [x] 配置预检查: `opc-preflight-check`
- [x] 路由器: `opc-router`
- [x] 状态管理: `opc-state`
- [x] 25 个专门 skills

### ✅ 流程文档
- [x] `playbooks/build-product.md` - 构建流程手册
- [x] `references/route-contract.md` - 路由契约规范
- [x] `references/execution-model.md` - 执行模型
- [x] `references/state-machine.md` - 状态机定义
- [x] 其他 14 个参考文档

### ✅ 配置文件
- [x] `.claude/settings.json` - Skills 目录配置
- [x] `team-config.json` - Team 配置定义

### ✅ 文档
- [x] `OPC_BUILD_TEAM_GUIDE.md` - 使用指南
- [x] `QUICK_TEST.md` - 快速测试指南
- [x] `SETUP_SUMMARY.md` - 本文档

## 如何使用

### 方式 1：使用主入口（推荐）

```bash
/opc-build-team
```

然后描述你的需求，系统会自动：
1. 使用 Router 分析需求
2. 确定需要的阶段
3. 按顺序执行各阶段
4. 生成交付报告

### 方式 2：使用 Router 自动路由

```bash
/opc-router
```

Router 会分析你的请求并产出 route contract，然后你可以确认或调整执行计划。

### 方式 3：直接调用特定阶段

```bash
/opc-context-intake    # 需求澄清
/opc-planner          # 规划
/opc-design-context   # 设计上下文
/opc-yapi             # YAPI 集成
/opc-builder          # 实现
/opc-reviewer         # 评审
/opc-reporter         # 报告
```

## 可用的 Skills

### 核心流程 Skills
1. **opc-build-team** - 主入口，协调整个流程
2. **opc-preflight-check** - 配置预检查，执行前验证依赖和配置
3. **opc-router** - 路由器，分析需求并规划执行链路
4. **opc-state** - 状态管理，追踪当前阶段

### 需求和规划
4. **opc-context-intake** - 需求澄清
5. **opc-planner** - 规划和任务分解
6. **opc-persona** - 角色管理
7. **opc-memory** - 上下文记忆

### 设计和接口
8. **opc-design-context** - 设计上下文提取
9. **opc-yapi** - YAPI 接口集成
10. **opc-tool-discovery** - 工具发现

### 实现和交付
11. **opc-builder** - 代码实现
12. **opc-reviewer** - 代码评审
13. **opc-reporter** - 交付报告
14. **opc-research** - 技术调研
15. **opc-rca** - 根因分析

### Git 和 CI/CD
16. **opc-branch-management** - 分支管理
17. **opc-git-commit-message** - Commit 消息生成
18. **opc-gitlab-mr** - GitLab MR 创建
19. **opc-pipeline-run** - Pipeline 执行

### 文档和评审
20. **opc-prd** - PRD 文档生成
21. **opc-pm-review** - PM 评审
22. **opc-openspec-change** - OpenSpec 变更
23. **opc-ceo** - 高层决策支持
24. **opc-trigger** - 触发器管理

## 典型工作流

### 场景 1：新功能开发
```
用户输入 → /opc-build-team
↓
Router 分析（识别为 build 流程）
↓
IntakePlanner 澄清需求
↓
IntakePlanner 制定计划
↓
Builder 实现代码
↓
Reviewer 评审
↓
Reporter 生成报告
```

### 场景 2：基于设计稿开发
```
用户输入 + Figma URL → /opc-build-team
↓
Router 分析（识别需要 Design 阶段）
↓
IntakePlanner 澄清需求
↓
DesignBridge 提取设计约束
↓
Builder 实现（遵循设计）
↓
Reviewer 评审（包括设计还原度）
↓
Reporter 生成报告
```

### 场景 3：YAPI 接口开发
```
用户输入 → /opc-build-team
↓
Router 分析（识别需要 YAPI）
↓
IntakePlanner 澄清需求
↓
InterfaceIntegrator 生成/分析接口
↓
Builder 实现业务逻辑
↓
InterfaceIntegrator 同步回 YAPI（如需要）
↓
Reviewer 评审
↓
Reporter 生成报告
```

## 关键特性

### 1. 智能路由
Router 会根据用户请求自动判断：
- 是否需要设计阶段
- 是否需要 YAPI 集成
- 使用哪种 YAPI 场景（gen/analyze/sync）
- 是否需要公司 Git 流程

### 2. 状态追踪
通过 `opc-state` 追踪当前阶段：
- intake（需求澄清）
- plan（规划）
- design（设计）
- build（实现）
- review（评审）
- report（报告）

### 3. 契约传递
各阶段通过 route contract 交接，确保：
- 依赖的产物已就绪
- 必要的确认已完成
- 降级路径已定义

### 4. 回退机制
Review 不通过时自动回退到 Build 阶段，修复后重新提交。

## 下一步行动

### 立即可用
系统已完全配置，可以立即使用：
```bash
/opc-build-team
```

### 可选配置

#### 1. 配置设计系统
如果需要设计支持，创建 `design/design-map.md`：
```markdown
# Design Map

## 设计系统
- 组件库：[链接]
- 设计规范：[链接]
- Figma 文件：[链接]

## 设计约束
- 颜色：[主题色]
- 字体：[字体规范]
- 间距：[间距系统]
```

#### 2. 配置 YAPI 集成
如果需要 YAPI 支持，配置 YAPI MCP server 或 HTTP fallback。

#### 3. 自定义 Skills
在 `skills/` 目录下创建新的 skill：
```markdown
---
name: my-custom-skill
version: 1.0.0
description: 自定义 skill 描述
triggers:
  - my-custom-skill
---

# my-custom-skill

## When To Use
...
```

## 故障排查

### Skills 不可见
1. 检查 `.claude/settings.json` 中的路径
2. 确认每个 skill 目录都有 SKILL.md
3. 重启 Claude Code 会话

### Router 路由错误
1. 检查 `references/route-contract.md`
2. 检查 `playbooks/build-product.md`
3. 查看 Router 的决策日志

### YAPI 集成失败
1. 确认 YAPI MCP server 已配置
2. 检查 `references/yapi-integration.md`
3. 使用降级路径（手动实现）

## 参考文档

- **使用指南**: `OPC_BUILD_TEAM_GUIDE.md`
- **快速测试**: `QUICK_TEST.md`
- **流程手册**: `playbooks/build-product.md`
- **路由契约**: `references/route-contract.md`
- **执行模型**: `references/execution-model.md`

## 支持

如有问题，请查看：
1. 使用指南中的常见问题部分
2. 各 skill 的 SKILL.md 文档
3. references/ 目录下的参考文档

---

**配置完成时间**: 2026-05-14
**Skills 数量**: 25（新增 opc-preflight-check）
**参考文档数量**: 17
**新特性**: ✨ 自动配置预检查
**状态**: ✅ 可用
