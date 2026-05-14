---
name: opc-tool-discovery
version: 0.3.0
description: Tool discovery skill for OPC. Selects suitable local or external tools and skills for each phase.
triggers:
  - opc-tool-discovery
  - tool discovery
  - 工具发现
---

# opc-tool-discovery

## When To Use

- 上线、实施或调研前需要确认工具和依赖 skill
- 需要本地优先选择并明确风险边界

## Required Inputs

- 当前阶段
- 当前任务目标

## Steps

1. 先检查本地已安装 skill 和仓库内资源。
2. 对公司交付场景，优先检查：
   - `skills/opc/skills/opc-branch-management/SKILL.md`
   - `skills/opc/skills/opc-git-commit-message/SKILL.md`
   - `skills/opc/skills/opc-gitlab-mr/SKILL.md`
   - `skills/opc/skills/opc-pipeline-run/SKILL.md`
3. 对接口相关研发场景，检查 `skills/opc/skills/opc-yapi/SKILL.md` 是否可用。
4. 如果当前任务需要 YAPI 协同，额外检查：
   - Level 0：当前会话是否能看到 YAPI MCP 工具，IDE 配置中是否存在 yapi-mcp 条目
   - Level 1：磁盘配置是否存在 yapi-mcp 相关配置
   - Level 2：当前会话是否已识别 MCP 定义
   - Level 3：原生 YAPI MCP 是否真正可调用
   - Level 4：`skills/opc/skills/opc-yapi/scripts/yapi_mcp_http.py` 的 HTTP fallback 是否可用
   - token / credential 是否存在
   - Python runtime 与相关脚本是否可执行
   - 首次 fallback 是否需要提示用户在 `settings.json` 中允许 Bash 规则
5. 对执行关键依赖做真实可用性检查，按场景至少覆盖：
   - 本地 skill 是否存在
   - MCP 是否可见且可调用
   - token / credential 是否存在
   - 网络或 intranet 是否可达
   - 脚本或运行时依赖是否可执行
   - fallback 是否可用
6. 如主路径不可用，再按 `skills/opc/references/dependency-policy.md` 输出降级路径。
7. 把依赖检查结果写成标准 `dependency_status` 摘要，供 `opc-state` 和 `opc-reporter` 消费。
8. 记录最终选择理由和风险边界。

## YAPI Dependency Status Shape

当场景涉及 `opc-yapi` 时，`dependency_status` 至少应能表达：

- `mcp_level`: `0` / `1` / `2` / `3` / `4`
- `native_mcp_visible`
- `ide_config_present`
- `fallback_available`
- `python_runtime_ready`
- `token_ready`
- `approval_hint_needed`
- `selected_route`: `native-mcp` / `http-fallback` / `blocked`

## Failure Handling

- 所需工具缺失：输出安全降级方案
- 工具文件存在但运行条件不满足：视为不可执行，而不是“已就绪”
- 来源不可追溯：不要推荐

## Outputs

- 候选工具清单
- 最终选择与理由
- `dependency_status`：主路径、fallback、阻塞项、确认要求
- 缺失依赖安装建议
- 高风险动作确认要求
