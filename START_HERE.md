# OPC Build Team - 立即开始使用

## ✅ 系统已就绪

OPC Build Team 已完全配置并可以使用。

## ✨ 新特性：自动配置预检查

系统现在会在执行前自动检查所有必要的配置：
- 基础环境（Git、Python、Node.js）
- 设计系统依赖（Figma MCP）
- YAPI 集成依赖
- Git 操作依赖

如有缺失，会提供详细的配置指引。查看 `PREFLIGHT_CHECK_GUIDE.md` 了解详情。

## 🚀 立即开始

### 第一步：重启 Claude Code 会话

为了让 Claude Code 识别新的 skills，请：
1. 退出当前会话
2. 重新进入 `/Users/duduhaoyuan/opc 3` 目录
3. 启动新的 Claude Code 会话

### 第二步：验证 Skills 可用

在新会话中输入：
```bash
/help
```

你应该能看到 `opc-build-team` 和其他 OPC skills。

### 第三步：开始使用

#### 方式 1：完整流程（推荐新手）
```bash
/opc-build-team
```
然后描述你的需求，例如：
- "实现用户登录功能"
- "根据设计稿实现新页面"
- "从 YAPI 生成订单接口"

#### 方式 2：智能路由（推荐熟练用户）
```bash
/opc-router
```
Router 会分析你的请求并产出执行计划，你可以确认或调整。

#### 方式 3：直接调用特定阶段
```bash
/opc-context-intake    # 需求澄清
/opc-planner          # 规划
/opc-builder          # 实现
/opc-reviewer         # 评审
/opc-reporter         # 报告
```

## 📋 快速测试

### 测试用例 1：简单功能
```
输入：实现一个 Hello World 函数
预期：系统执行完整流程并生成报告
```

### 测试用例 2：带设计的构建
```
输入：根据这个设计实现登录页面 [附带设计图]
预期：系统插入 design-context 阶段
```

### 测试用例 3：YAPI 集成
```
输入：从 YAPI 生成用户列表接口
预期：系统插入 yapi(gen) 阶段
```

## 📚 完整文档

- **使用指南**: `OPC_BUILD_TEAM_GUIDE.md` - 详细使用说明
- **快速测试**: `QUICK_TEST.md` - 测试步骤和故障排查
- **配置总结**: `SETUP_SUMMARY.md` - 完整配置清单

## 🎯 典型使用场景

### 场景 1：新功能开发
```
/opc-build-team

我需要实现用户登录功能，支持账号密码和第三方登录
```

### 场景 2：基于设计开发
```
/opc-build-team

根据这个 Figma 实现用户中心页面
[Figma URL]
```

### 场景 3：接口开发
```
/opc-build-team

从 YAPI 生成订单列表接口并实现前端展示
```

## ⚙️ 系统配置

### 已配置组件
- ✅ 25 个 Skills（包括新的 opc-build-team）
- ✅ 8 个 Playbooks
- ✅ 17 个 Reference 文档
- ✅ .claude/settings.json 配置

### 可选配置

#### 1. 设计系统集成
创建 `design/design-map.md`：
```markdown
# Design Map

## 设计系统
- 组件库：[链接]
- 设计规范：[链接]

## 设计约束
- 颜色：[主题色]
- 字体：[字体规范]
```

#### 2. YAPI 集成
配置 YAPI MCP server 或 HTTP fallback。

## 🔧 故障排查

### Skills 不可见
1. 确认 `.claude/settings.json` 存在
2. 重启 Claude Code 会话
3. 检查 skills 目录路径

### Router 路由错误
1. 检查 `references/route-contract.md`
2. 检查 `playbooks/build-product.md`

## 📞 获取帮助

- 查看使用指南：`OPC_BUILD_TEAM_GUIDE.md`
- 查看快速测试：`QUICK_TEST.md`
- 查看配置总结：`SETUP_SUMMARY.md`

---

**现在就开始使用吧！** 🎉

重启 Claude Code 会话，然后输入 `/opc-build-team` 开始你的第一个任务。
