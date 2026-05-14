# 配置预检查机制说明

## 概述

OPC Build Team 现在包含自动配置预检查机制，在执行任何阶段前会先验证所有必要的依赖和配置。

## 工作原理

### 1. 自动触发
当你使用 `/opc-build-team` 时，系统会：
1. 分析你的请求
2. 确定需要哪些依赖
3. 执行配置检查
4. 如有缺失，提供补全指引

### 2. 检查类型

#### 基础环境检查
- Git 是否可用
- Python 运行时（如需要 YAPI）
- Node.js 运行时（如需要前端构建）

#### 设计系统检查
**触发条件**：
- 请求包含 Figma URL
- 请求包含设计图片
- Router 判断需要 Design 阶段

**检查项**：
- `design/design-map.md` 是否存在
- Figma MCP 是否配置

#### YAPI 集成检查
**触发条件**：
- 明确提到 YAPI
- 请求涉及接口生成/分析/同步

**检查项**：
- YAPI MCP server 是否配置
- YAPI token 是否设置
- Python 运行时是否可用

#### Git 操作检查
**触发条件**：
- 需要创建分支
- 需要提交代码
- 需要创建 MR/PR

**检查项**：
- Git 仓库是否初始化
- Git 用户信息是否配置
- 远程仓库是否配置

## 检查结果示例

### 全部就绪
```
🔍 配置预检查报告

✅ 基础环境
  ✓ Git 可用
  ✓ Python 3.9.0 可用

✅ YAPI 依赖
  ✓ YAPI MCP 已配置
  ✓ YAPI_TOKEN 已设置

继续执行...
```

### 有缺失配置
```
🔍 配置预检查报告

✅ 基础环境
  ✓ Git 可用

❌ YAPI 依赖
  ✗ YAPI MCP 未配置
  ✗ YAPI_TOKEN 未设置

建议：
1. 配置 YAPI MCP 或选择降级执行
2. 设置 YAPI_TOKEN 环境变量

你想如何处理？
[1] 配置 YAPI MCP（推荐）
[2] 使用 HTTP Fallback
[3] 降级执行（跳过 YAPI）
```

## 用户选项

### 选项 1：补全配置
系统会提供详细的配置指引，你补全后重新执行。

### 选项 2：降级执行
对于可选依赖，可以选择降级执行：
- YAPI 缺失 → 手动实现接口
- 公司 Git skills 缺失 → 使用手动清单

### 选项 3：跳过检查
如果你确定不需要某些依赖，可以选择跳过检查继续执行。

## 配置指引

### 配置 Figma MCP
```bash
# 1. 安装 Figma MCP server
npm install -g @figma/mcp-server

# 2. 获取 Figma API token
# 访问 https://www.figma.com/developers/api#access-tokens

# 3. 在 Claude Code 设置中添加 MCP 配置
```

### 配置 YAPI
```bash
# 方式 1：使用 YAPI MCP（推荐）
# 安装 YAPI MCP server 并配置

# 方式 2：使用 HTTP Fallback
export YAPI_BASE_URL="https://yapi.your-company.com"
export YAPI_TOKEN="your-token"
```

### 配置 Git
```bash
# 初始化仓库
git init

# 配置用户信息
git config user.name "Your Name"
git config user.email "your.email@company.com"

# 配置远程仓库
git remote add origin <repository-url>
```

## 优势

### 1. 提前发现问题
在执行前就发现配置缺失，避免执行到一半才报错。

### 2. 清晰的指引
提供详细的配置步骤，不需要自己查文档。

### 3. 灵活的选择
可以选择补全配置、降级执行或跳过检查。

### 4. 节省时间
不需要反复尝试和调试，一次性解决配置问题。

## 常见问题

### Q: 每次都要检查吗？
A: 是的，但检查很快（< 5 秒），且只检查相关的依赖。

### Q: 可以禁用预检查吗？
A: 可以选择跳过检查，但不推荐。

### Q: 检查失败了怎么办？
A: 按照提供的指引补全配置，或选择降级执行。

### Q: 降级执行有什么影响？
A: 某些自动化功能会变成手动操作，但核心流程不受影响。

## 下一步

现在 OPC Build Team 已经包含完整的预检查机制，可以：
1. 重启 Claude Code 会话
2. 使用 `/opc-build-team` 开始任务
3. 系统会自动检查配置并提供指引
