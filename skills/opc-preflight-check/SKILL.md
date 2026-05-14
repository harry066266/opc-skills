---
name: opc-preflight-check
version: 1.0.0
description: 执行前配置预检查。验证所有必要的依赖、配置和工具是否就绪，避免执行到一半才发现缺少配置。
triggers:
  - opc-preflight-check
  - preflight
  - 预检查
---

# opc-preflight-check

在执行 OPC Build Team 流程前，检查所有必要的配置和依赖是否就绪。

## When To Use

- 在执行 `opc-build-team` 之前自动调用
- 用户明确要求检查配置
- 执行涉及外部依赖的 skill 之前

## Required Inputs

- 用户请求或计划执行的 route contract
- 可选：已知的依赖需求列表

## Checks

### 1. 基础环境检查

**检查项**：
- [ ] Git 是否可用（如需要 Git 操作）
- [ ] Python 运行时（如需要 YAPI）
- [ ] Node.js 运行时（如需要前端构建）
- [ ] 必要的命令行工具（gh、glab 等）

**如何检查**：
```bash
git --version
python3 --version
node --version
gh --version  # 如需要 GitHub 操作
```

### 2. 设计系统依赖检查

**触发条件**：
- 用户请求包含 Figma URL
- 用户请求包含设计图片
- Router 判断需要 Design 阶段

**检查项**：
- [ ] `design/design-map.md` 是否存在
- [ ] Figma MCP 是否配置（如有 Figma URL）
- [ ] 设计文件是否可访问

**如何检查**：
```bash
# 检查 design-map.md
test -f design/design-map.md

# 检查 Figma MCP（通过 MCP 工具列表）
# 如果不可用，提示用户配置
```

**缺失时的提示**：
```
❌ 设计系统依赖缺失

你的请求包含 Figma URL，但以下配置缺失：
1. Figma MCP 未配置

请先完成以下配置：

1. 配置 Figma MCP：
   - 安装 Figma MCP server
   - 在 Claude Code 设置中添加 Figma MCP 配置
   - 获取 Figma API token

2. 创建设计映射文件（可选）：
   创建 design/design-map.md 并添加设计系统信息

完成配置后，重新运行 /opc-build-team
```

### 3. YAPI 依赖检查

**触发条件**：
- 用户明确提到 YAPI
- Router 判断需要 YAPI 阶段
- 请求涉及接口生成、分析或同步

**检查项**：
- [ ] YAPI MCP server 是否配置
- [ ] YAPI HTTP fallback 是否可用
- [ ] YAPI token 是否配置
- [ ] Python 运行时是否可用
- [ ] `opc-yapi` skill 是否存在

**如何检查**：
```bash
# 检查 opc-yapi skill
test -f skills/opc-yapi/SKILL.md

# 检查 Python
python3 --version

# 检查 YAPI MCP（通过 MCP 工具列表）
# 检查环境变量
echo $YAPI_TOKEN
```

**缺失时的提示**：
```
❌ YAPI 依赖缺失

你的请求需要 YAPI 集成，但以下配置缺失：
- [ ] YAPI MCP server 未配置
- [ ] YAPI token 未设置

请选择以下方式之一：

方式 1：配置 YAPI MCP（推荐）
1. 安装 YAPI MCP server
2. 配置 YAPI_TOKEN 环境变量
3. 在 Claude Code 设置中添加 YAPI MCP

方式 2：使用 HTTP Fallback
1. 配置 YAPI_BASE_URL 环境变量
2. 配置 YAPI_TOKEN 环境变量

方式 3：降级执行（不推荐）
继续执行但跳过 YAPI 集成，手动实现接口

你想选择哪种方式？
```

### 4. Git 操作依赖检查

**触发条件**：
- 需要创建分支
- 需要提交代码
- 需要创建 MR/PR
- 需要运行 Pipeline

**检查项**：
- [ ] Git 仓库是否初始化
- [ ] Git 用户信息是否配置
- [ ] 远程仓库是否配置（如需要 push）
- [ ] GitLab/GitHub CLI 是否可用（如需要 MR/PR）
- [ ] 公司 Git skills 是否存在

**如何检查**：
```bash
# 检查 Git 仓库
git rev-parse --git-dir

# 检查 Git 配置
git config user.name
git config user.email

# 检查远程仓库
git remote -v

# 检查 GitLab CLI
glab --version

# 检查公司 Git skills
test -f skills/opc-branch-management/SKILL.md
test -f skills/opc-git-commit-message/SKILL.md
test -f skills/opc-gitlab-mr/SKILL.md
```

**缺失时的提示**：
```
❌ Git 操作依赖缺失

你的请求需要 Git 操作，但以下配置缺失：
- [ ] Git 仓库未初始化
- [ ] Git 用户信息未配置

请完成以下配置：

1. 初始化 Git 仓库（如需要）：
   git init

2. 配置 Git 用户信息：
   git config user.name "Your Name"
   git config user.email "your.email@company.com"

3. 配置远程仓库（如需要 push）：
   git remote add origin <repository-url>

完成配置后，重新运行 /opc-build-team
```

### 5. 公司特定依赖检查

**触发条件**：
- 需要公司特定的 Git 流程
- 需要公司特定的 CI/CD 流程

**检查项**：
- [ ] `opc-branch-management` skill 是否存在
- [ ] `opc-git-commit-message` skill 是否存在
- [ ] `opc-gitlab-mr` skill 是否存在
- [ ] `opc-pipeline-run` skill 是否存在

**如何检查**：
```bash
test -f skills/opc-branch-management/SKILL.md
test -f skills/opc-git-commit-message/SKILL.md
test -f skills/opc-gitlab-mr/SKILL.md
test -f skills/opc-pipeline-run/SKILL.md
```

**缺失时的提示**：
```
⚠️ 公司特定 Skills 缺失

以下公司特定的 skills 不可用：
- opc-gitlab-mr

这些 skills 是公司本地能力，不影响核心构建流程。
系统会降级到手动操作或生成操作清单。

是否继续执行？
```

## Execution Flow

### 1. 分析请求
根据用户请求或 route contract，确定需要检查的依赖类型：
- 是否包含 Figma URL → 需要设计系统检查
- 是否提到 YAPI → 需要 YAPI 检查
- 是否需要 Git 操作 → 需要 Git 检查
- 是否需要公司流程 → 需要公司依赖检查

### 2. 执行检查
按优先级执行检查：
1. 基础环境（必须）
2. 关键依赖（阻塞性）
3. 可选依赖（可降级）

### 3. 生成报告
```
🔍 配置预检查报告

✅ 基础环境
  ✓ Git 可用
  ✓ Python 3.9.0 可用
  ✓ Node.js 18.0.0 可用

❌ YAPI 依赖
  ✗ YAPI MCP 未配置
  ✗ YAPI_TOKEN 未设置

⚠️ 公司依赖
  ⚠ opc-gitlab-mr 不可用（可降级）

建议：
1. 配置 YAPI MCP 或选择降级执行
2. 公司 MR 流程将使用手动清单

是否继续执行？
```

### 4. 用户决策
根据检查结果，让用户选择：
- **全部就绪**：直接继续执行
- **有阻塞性缺失**：提供配置指引，等待用户补全
- **有可选缺失**：询问是否降级执行

## Outputs

- 配置检查报告
- 缺失配置的补全指引
- 降级执行方案（如适用）
- 是否可以继续执行的判断

## Integration with opc-build-team

在 `opc-build-team` 的开头自动调用：

```markdown
## Step 0: Preflight Check

在执行任何阶段前，先运行 `opc-preflight-check`：
1. 分析用户请求，确定依赖需求
2. 执行配置检查
3. 如有缺失，提供补全指引并等待用户确认
4. 用户补全配置后，继续执行主流程
```

## Failure Handling

### 阻塞性依赖缺失
- 停止执行
- 提供清晰的配置指引
- 等待用户补全配置

### 可选依赖缺失
- 提供降级方案
- 询问用户是否接受降级
- 记录降级决策到 route contract

### 用户选择跳过检查
- 记录跳过决策
- 在执行过程中遇到依赖问题时，再次提示

## Notes

- 预检查应该快速完成（< 5 秒）
- 检查结果应该清晰易懂
- 提供的配置指引应该可操作
- 支持用户选择跳过检查（风险自负）
