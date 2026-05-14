# MCP 可用性检查与 HTTP 降级

首次执行 YAPI 操作前，按以下流程确认 MCP 工具链可用性。

## 目录

按需跳转，避免整文件加载。

- [检查流程](#检查流程) — Level 0/1/2/3 探测原生 MCP / 配置 / Token 的步骤
- [决策路由](#决策路由) — 基于检查结果选择"原生调用 / HTTP 降级 / 引导安装"
- [HTTP 降级模式](#http-降级模式) — `yapi_mcp_http.py` 调用方式、外网/内网切换、settings.json 授权
- [常见误报处理](#常见误报处理) — Token 过期、IDE 未识别等典型场景
- [统一 MCP 工具调用规范](#统一-mcp-工具调用规范) — 所有子命令调 yapi 工具的通用包装规则

## 检查流程

### Level 0: MCP 环境诊断与安装引导

在检查 MCP 工具是否可用之前，先确认当前环境是否已配置 yapi-mcp。

#### Step 1: 检测当前可用工具

扫描当前会话的可用工具列表，查找名称中包含 `yapi` 的 MCP 工具（如 `mcp__yapi-mcp__*`、`mcp__yapi-mcp-server__*` 等）。

- **找到** → 跳过 Level 0，直接进入 Level 3 验证
- **未找到** → 继续 Step 2

#### Step 2: 识别 IDE 并检查 MCP 配置

按以下顺序探测当前 IDE 类型，并读取对应的 MCP 配置文件：

| IDE | 配置文件路径 | 格式 | 匹配方式 |
|---|---|---|---|
| **Trae（项目级）** | `<项目根>/.trae/mcp.json` | JSON，`mcpServers` 对象或数组 | 两种都要尝试，检查 `url` 字段 |
| **Trae（全局，Windows）** | `%APPDATA%\Trae\User\mcp.json`、`%APPDATA%\Trae CN\User\mcp.json` | 同上 | 同上 |
| **Trae（全局，macOS）** | `~/Library/Application Support/Trae/User/mcp.json`、`~/Library/Application Support/Trae CN/User/mcp.json` | 同上 | 同上 |
| **Trae（全局，Linux）** | `~/.config/Trae/User/mcp.json`、`~/.config/Trae CN/User/mcp.json` | 同上 | 同上 |
| **Cursor** | `<项目根>/.cursor/mcp.json`、`~/.cursor/mcp.json` | JSON，`mcpServers` 为对象 | 遍历对象值，检查 `url` 字段 |
| **VS Code（项目级）** | `<项目根>/.vscode/mcp.json` | JSON，`servers` 为对象（也兼容 `mcpServers`） | 遍历对象值，检查 `url` 字段 |
| **VS Code（全局，Windows）** | `%APPDATA%\Code\User\mcp.json`、`%APPDATA%\Code - Insiders\User\mcp.json`、`%APPDATA%\VSCodium\User\mcp.json` | 同上 | 同上 |
| **VS Code（全局，macOS）** | `~/Library/Application Support/Code/User/mcp.json`（Insiders / VSCodium 同目录结构） | 同上 | 同上 |
| **VS Code（全局，Linux）** | `~/.config/Code/User/mcp.json`（Insiders / VSCodium 同目录结构） | 同上 | 同上 |
| **Codex** | `~/.codex/config.toml` | TOML | 文本搜索 `url` 值 |
| **Claude Code** | `~/.claude.json` | JSON，`mcpServers` 为对象 | 遍历对象值，检查 `url` 字段 |

**匹配规则**：不依赖 server key 名称，而是检查条目的 **URL 是否包含 `yapi-mcp/http`** 路径特征。

#### Step 3: 综合决策（选择通道）

基于 Step 1（当前会话）+ Step 2（IDE 配置）结果选通道。**Python 可用性不前置探测**——默认"先执行再说"，失败再按 Step 4 分流。

| 会话 MCP 工具 | IDE 有 yapi-mcp 配置 | 行为 |
|---|---|---|
| 有 | 有/无 | 走 Level 3 原生 MCP 工具，不需要 HTTP 降级 |
| 无 | 有 | 提示用户重启 IDE / 重新加载 MCP（原生是最终目标）；**同时立即**走 HTTP 降级（脚本自动从配置提取 token） |
| 无 | 无 | 按「各 IDE 安装配置模板」引导装 MCP；**同时立即**走 HTTP 降级（token 需用户通过 `--yapi-token` 参数或 `YAPI_MCP_TOKEN` 环境变量显式提供） |

引导安装 MCP 时**不阻塞等待**——把要装什么说清楚，用户回来告知就绪再重试。用户表示暂不安装，礼貌停止并说明缺什么。

#### Step 4: HTTP 降级执行与失败诊断

降级脚本仅依赖 Python 3 标准库，**直接执行，按退出特征诊断**，不前置探测。

**首次调用**（按平台选命令）：
- macOS / Linux：`python3 scripts/yapi_mcp_http.py tools-list`
- Windows：`python scripts/yapi_mcp_http.py tools-list`

**结果分流表**

| 退出码 | stdout | stderr | 判定 | 下一步 |
|---|---|---|---|---|
| 0 | 有 JSON 输出 | — | ✅ 可用 | 记下实际命令（`python` 或 `python3`），本会话内所有后续调用复用 |
| 0 | **空** | 空 | ⚠️ Windows Store stub（假成功） | 跑 `where python` / `which python` 确认，若路径在 `WindowsApps` 下即判为未装，跳「Python 安装指引」 |
| ≠ 0 | — | `command not found` / `not recognized` / `No such file` | ❌ Python 未装 | 跳「Python 安装指引」 |
| ≠ 0 | — | `ModuleNotFoundError` 之类（标准库应齐，极少见） | ⚠️ 版本异常 | 让用户确认 Python ≥ 3.8 |
| ≠ 0 | — | 业务报错（token / 网络 / endpoint） | Python 在，Level 4 自身失败 | 按本文档「常见误报处理」/「端点切换」处理 |

**命令固化**：判定可用后，命令在会话内锁死，不每次重探。若本会话内脚本突然失败且之前成功，先查 token 和网络，不是 Python。

#### 各 IDE 安装配置模板

**Claude Code** (`~/.claude.json`)：
```json
{
  "mcpServers": {
    "yapi-mcp": {
      "url": "http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http?yapi_token=<TOKEN>"
    }
  }
}
```

**Trae**（项目级 `.trae/mcp.json` 或全局 `Trae/User/mcp.json`）：
```json
{
  "mcpServers": {
    "yapi-mcp": {
      "type": "http",
      "url": "http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http?yapi_token=<TOKEN>"
    }
  }
}
```

> 全局配置路径：Windows `%APPDATA%\Trae\User\mcp.json`；macOS `~/Library/Application Support/Trae/User/mcp.json`；Linux `~/.config/Trae/User/mcp.json`。Trae CN 把 `Trae` 替换为 `Trae CN`。旧版 Trae 文档里的数组格式也兼容。

**Cursor** (`.cursor/mcp.json`)：
```json
{
  "mcpServers": {
    "yapi-mcp": {
      "url": "http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http?yapi_token=<TOKEN>"
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`)：
```json
{
  "servers": {
    "yapi-mcp": {
      "url": "http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http?yapi_token=<TOKEN>"
    }
  }
}
```

**Codex** (`~/.codex/config.toml`)：
```toml
[mcp_servers.yapi-mcp]
type = "url"
url = "http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http?yapi_token=<TOKEN>"
```

#### Python 安装指引

HTTP 降级只需 Python 3.8+（仅依赖标准库）。装完**开新终端**验证 `python --version` 或 `python3 --version` 返回真实版本号（非空、非 stub）。

**Windows**（按推荐度）

1. **winget**（Windows 10/11 自带）
   ```powershell
   winget install --id Python.Python.3.12 -e
   ```
   装完 `python` 进 PATH；`python3` 可能仍是 stub，HTTP 降级脚本统一用 `python`。
2. **python.org installer**：<https://www.python.org/downloads/windows/>
   - 勾选 **Add python.exe to PATH**
   - 建议勾选 **Install launcher for all users**（提供 `py` 命令）
3. **Microsoft Store**：搜 "Python 3.12"（正版，不是 stub）

> **Windows 常见坑**：`python --version` 无输出 + 弹出 Microsoft Store 页面，说明 PATH 里 `WindowsApps` 的 stub 排在真实 Python 前。两种解法任选：
> - 系统属性 → 环境变量 → PATH → 把真实 Python 路径挪到 `WindowsApps` 之前
> - 设置 → 应用 → 应用执行别名 → 关闭 "App Installer python.exe / python3.exe"

**macOS**

```bash
# 推荐：Homebrew
brew install python@3.12

# 或：python.org 官方 installer
# https://www.python.org/downloads/macos/
```
装完 `python3` 立即可用；`python` 通常不会自动别名，降级脚本统一用 `python3`。

**Linux**

```bash
# Debian / Ubuntu
sudo apt update && sudo apt install -y python3

# RHEL / Fedora
sudo dnf install -y python3

# Arch
sudo pacman -S python
```
大部分发行版默认已装 Python 3。

### Level 1: 磁盘配置检查

- 确认 MCP 配置文件中包含 yapi-mcp 相关条目（按 URL 特征 `yapi-mcp/http` 匹配）
- 仅证明有人编辑过配置，不证明可用

### Level 2: 当前会话可见性

- 会话不再报 `unknown MCP server`
- 证明桌面会话能识别 MCP 定义

### Level 3: 原生工具调用可用

- 实际 YAPI 工具调用成功（如 `yapi_get_service_identifier`）
- **不依赖** `resources/list` 结果——该 server 可能不实现资源 API
- `notifications/initialized` 返回 `Method not found` 也**不是**阻断

### Level 4: HTTP 降级可用

- MCP-over-HTTP 调用成功（通过端点 + token）
- 即使当前会话不认识原生 MCP server，此路径仍可工作

## 决策路由

```
Level 0 Step 1-2：扫会话 MCP 工具 + 扫 IDE 配置（仅信息收集）
        ↓
Level 0 Step 3：查表选通道
   ├─ 会话有 MCP 工具 → 走 Level 3 原生调用
   └─ 会话无 MCP 工具 → 同时启动 HTTP 降级（Level 4）
                         并按需引导 MCP 安装（不阻塞）
        ↓
Level 4 执行（Step 4）：直接跑 python[3] scripts/yapi_mcp_http.py ...
   ├─ 退出 0 + 有输出 → ✅ 命令固化，继续任务
   ├─ 退出 0 + 无输出 → ⚠️ Windows Store stub，按「Python 安装指引」装真实 Python
   ├─ 退出 ≠ 0 + command not found → ❌ 跳「Python 安装指引」
   └─ 退出 ≠ 0 + token/网络/endpoint 错 → 按「常见误报处理」
```

## HTTP 降级模式

### 一次性授权（首次降级时必须引导用户）

HTTP 降级通过 Bash 调用 `yapi_mcp_http.py`，默认每次调用都会弹审批，一个完整流程可能需要点 4~6 次确认。

**首次判定进入 Level 4 时**，在执行第一次 Bash 调用前，先向用户输出以下提示（然后再照常发起调用，后续不再重复提示）：

> 当前会话没有原生 yapi-mcp，将走 HTTP 降级（通过 `scripts/yapi_mcp_http.py`）。为避免每次 Bash 调用都弹审批，建议把下面这条加到你的 `settings.json` 的 `permissions.allow` 里（只需配置一次）：
>
> ```json
> "Bash(python3 *yapi_mcp_http.py*)",
> "Bash(python *yapi_mcp_http.py*)"
> ```
>
> 加好后本次及后续的 YAPI HTTP 降级调用都会自动放行。如果暂时不想改配置，我会逐条请求审批继续执行。

不要强制等待用户配置完再继续——用户没回应也按原流程发起调用，只是审批次数多。

### 入口脚本

`scripts/yapi_mcp_http.py`（仅依赖 Python 3 标准库）

### 默认配置

- 端点（**默认外网，失败再切内网**）：
  - 外网（默认）：`http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http`
  - 内网（外网不通时切换）：`http://10.217.161.5/mcp-server/yapi-mcp/http`
  - 切换方式：`--base-url` 参数 或 环境变量 `YAPI_MCP_BASE_URL`
  - 切换时机：外网调用出现连接超时 / DNS 失败 / 网络不可达时，向用户确认是否在内网，确认后切换重试。用户主动声明环境时直接采用，跳过试探。
- Token 来源（按优先级）：
  1. `--yapi-token` 命令行参数
  2. `YAPI_MCP_TOKEN` 环境变量
  3. **多 IDE 自动发现**：按以下顺序搜索 MCP 配置，匹配 URL 中包含 `yapi-mcp/http` 的条目，提取 `yapi_token` 查询参数：
     - `~/.claude.json`（Claude Code，尊重 `CLAUDE_CONFIG_DIR`，优先当前项目配置）
     - `.trae/mcp.json`（Trae 项目级，兼容对象和数组格式）
     - Trae 全局配置（兼容对象和数组格式）：
       - Windows：`%APPDATA%\Trae\User\mcp.json`、`%APPDATA%\Trae CN\User\mcp.json`
       - macOS：`~/Library/Application Support/Trae/User/mcp.json`、`~/Library/Application Support/Trae CN/User/mcp.json`
       - Linux：`~/.config/Trae/User/mcp.json`、`~/.config/Trae CN/User/mcp.json`
     - `.cursor/mcp.json`、`~/.cursor/mcp.json`（Cursor，项目级 + 用户级）
     - `.vscode/mcp.json`（VS Code 项目级，`servers` 或 `mcpServers` 字段）
     - VS Code / Insiders / VSCodium 全局配置：
       - Windows：`%APPDATA%\Code\User\mcp.json`、`%APPDATA%\Code - Insiders\User\mcp.json`、`%APPDATA%\VSCodium\User\mcp.json`
       - macOS：`~/Library/Application Support/Code/User/mcp.json`（其他产品同路径替换目录名）
       - Linux：`~/.config/Code/User/mcp.json`（其他产品同路径替换目录名）
     - `~/.codex/config.toml`（Codex，正则提取）
  - 不依赖 server key 名称，`yapi-mcp`、`yapi-mcp-server` 或任意 key 都能匹配
- 查询参数：脚本自动附加 `yapi_token` 到最终 URL
- 若任一 IDE 已配置 yapi-mcp 并包含 token，一般**无需额外设 `YAPI_MCP_TOKEN`**——脚本会直接复用

### 握手顺序

1. `initialize`（传 protocolVersion + clientInfo）
2. `notifications/initialized`（可能返回 Method not found，不阻断）
3. `tools/list` 或 `tools/call`

### 就绪验证

```bash
# 1. 验证端点存活
python3 scripts/yapi_mcp_http.py tools-list

# 2. 解析目标服务
python3 scripts/yapi_mcp_http.py call \
  --tool yapi_get_service_identifier \
  --args-json '{"program_name":"foo-bar"}'

# 3. 查看接口列表
python3 scripts/yapi_mcp_http.py call \
  --tool yapi_get_interface_list \
  --args-json '{"program_name":"foo-bar"}'
```

### 关键原则

1. **原生 MCP 缺失不是任务终点**——只要端点和 token 可用，HTTP 降级能完成全部工作
2. **先解析服务再写入**——`yapi_get_service_identifier` 是最安全的写入前调用
3. **不假设仓库名等于 program_name**——下划线/连字符漂移常见
4. **每次写入后回读验证**——确认 service_id 和 program_name 匹配

## 常见误报处理

| 现象 | 是否阻断 | 处理 |
|---|---|---|
| `resources/list` → `Method not found` | 否 | 忽略，尝试真实工具调用 |
| `notifications/initialized` → `Method not found` | 否 | 忽略，继续 tools/list 或 tools/call |
| 列表 API 拒绝 page size | 否 | 减小 limit 重试 |
| 真实工具调用失败 | 是 | 检查 token、URL、网络、目标服务、工具参数 |

## 统一 MCP 工具调用规范

所有子命令中需要调用 yapi-mcp 工具时，统一按以下规则执行：

### 调用优先级

1. **原生 MCP 工具**（Level 3 可用时）：直接调用 `yapi_get_interface_info`、`yapi_set_interface` 等工具
2. **HTTP 降级**（Level 3 不可用、Level 4 可用时）：通过 `scripts/yapi_mcp_http.py` 发起等效调用

### HTTP 降级调用模板

```bash
# 查询类（读取接口信息、列表、服务标识等）
python3 <skill_root>/scripts/yapi_mcp_http.py call \
  --tool <tool_name> \
  --args-json '<json_arguments>'

# 示例：获取服务标识
python3 <skill_root>/scripts/yapi_mcp_http.py call \
  --tool yapi_get_service_identifier \
  --args-json '{"program_name":"foo-bar"}'

# 示例：获取接口详情
python3 <skill_root>/scripts/yapi_mcp_http.py call \
  --tool yapi_get_interface_info \
  --args-json '{"interface_id":12345,"format_type":"hump"}'

# 示例：写入接口
python3 <skill_root>/scripts/yapi_mcp_http.py call \
  --tool yapi_set_interface \
  --args-json '{"path":"/api/xxx","method":"GET","title":"xxx","mcp_sid":"330184"}'

# 示例：Mock 操作
python3 <skill_root>/scripts/yapi_mcp_http.py call \
  --tool yapi_advmock_save \
  --args-json '{"interface_id":12345,"project_id":"330184","name":"默认成功","res_body":"{...}"}'
```

> `<skill_root>` 指本 skill 的根目录（即 `SKILL.md` 所在目录）。

### 工具名称映射

原生 MCP 工具名与 HTTP 降级工具名**完全一致**，参数也一致，无需额外转换：

| 原生 MCP 工具 | HTTP 降级 --tool 参数 |
|---|---|
| `yapi_get_interface_info` | `yapi_get_interface_info` |
| `yapi_get_interface_list` | `yapi_get_interface_list` |
| `yapi_set_interface` | `yapi_set_interface` |
| `yapi_get_service_identifier` | `yapi_get_service_identifier` |
| `yapi_set_service_identifier` | `yapi_set_service_identifier` |
| `yapi_advmock_list` | `yapi_advmock_list` |
| `yapi_advmock_save` | `yapi_advmock_save` |
| `yapi_advmock_delete` | `yapi_advmock_delete` |
| `yapi_advmock_toggle` | `yapi_advmock_toggle` |

### 子命令引用方式

各子命令文档中只需要写 MCP 工具名称和参数，不需要区分调用模式。执行时按本文档的决策路由自动选择原生或 HTTP 降级路径。如果子命令的 `allowed-tools` 包含 `shell`，则 HTTP 降级可用。
