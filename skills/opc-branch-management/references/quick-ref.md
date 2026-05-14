# Branch Management 速查卡

## MCP 选择矩阵

| GitLab 主机 | MCP 系列 | Dev | Feature | Release | Fix | List | Merge |
|------------|---------|-----|---------|--------|-----|------|-------|
| `gitlab.myhexin.com` | `inner` | `code_fork_dev` | `code_fork_feature` | `code_fork_dev` | `code_fork_fix` | `code_list_branch` | `code_merge_branch` |
| `gitlab-oversea.myhexin.com` | `inner` | `code_fork_dev` | `code_fork_feature` | `code_fork_dev` | `code_fork_fix` | `code_list_branch` | `code_merge_branch` |
| `gitlab-outer.myhexin.com` | `outer` | `code_outer_fork_dev` | `code_outer_fork_feature` | `code_outer_fork_dev` | `code_outer_fork_fix` | `code_outer_list_branch` | `code_outer_merge_branch` |

**注意：** Release 分支使用 `code_fork_dev`（与 dev 相同），因为两者都需要 `create_from` 参数。

## 必需参数

| 操作 | 必需参数 | 说明 |
|-----|---------|------|
| 创建 dev | `gitlab_url`, `branch_name`, `create_from` | create_from = 来源分支名 |
| 创建 feature | `gitlab_url`, `branch_name` | create_from 可选 |
| 创建 release | `gitlab_url`, `branch_name`, `create_from` | create_from = 来源分支名 |
| 创建 fix | `gitlab_url`, `branch_name`, `from_tag` | from_tag = 来源 tag |
| 列出分支 | `gitlab_url` | |
| 合并 | `gitlab_url`, `branch`, `target_branch` | target_branch 通常可自动推断 |

## 分支命名规则

| 规则 | 说明 |
|------|------|
| 允许字符 | `A-Za-z0-9._-` |
| 保留前缀 | `feature-`, `release-`, `fix-` |
| feature 类型 | 自动添加 `feature-` 前缀 |
| release 类型 | 自动添加 `release-` 前缀 |
| fix 类型 | 自动添加 `fix-` 前缀 |
| custom 类型 | 禁止使用保留前缀，冲突时加 `work-` 前缀 |
| 空名称 | 报错停止 |

## 脚本引用

```bash
SKILL_DIR=<skill-dir>  # 技能目录路径

# 获取仓库上下文（始终先执行）
python3 $SKILL_DIR/scripts/branch_context.py

# 验证/规范化分支名
python3 $SKILL_DIR/scripts/branch_rules.py --name "原始名称" --type feature|release|fix|custom

# 仅验证不强制类型
python3 $SKILL_DIR/scripts/branch_rules.py --validate "分支名"

# 检查冲突并建议替代
python3 $SKILL_DIR/scripts/branch_rules.py --suggest "payment" --type feature \
  --existing "origin/feature-payment" --existing "origin/feature-payment-20260326"
```

## branch_context.py 输出字段

| 字段 | 说明 |
|------|------|
| `git_root` | 仓库根目录 |
| `current_branch` | 当前分支 |
| `gitlab_host` | GitLab 主机名 |
| `gitlab_url` | 用于 MCP 的规范化 GitLab URL |
| `mcp_family` | `inner` 或 `outer` |
| `supported` | 是否支持 code-manager MCP |
| `main_branch` | 检测到的主分支（master/main） |
| `default_branch` | origin 的默认分支 |
| `repo_state` | `clean` 或 `dirty` |
| `has_uncommitted_changes` | 布尔值 |
| `feature_release_pairs` | feature → release 映射（用于合并推断） |
| `recent_tags` | 最近 10 个 tags |
| `remote_tracking_branches` | 所有远程跟踪分支 |

## 合并目标推断

| 源分支 | 默认目标 | 可覆盖？ |
|-------|---------|---------|
| `feature-*` | 来自 feature_release_pairs 的匹配 `release-*` | 是 |
| `release-*` | `master` 或 `default_branch` | 通常否 |
| `fix-*` | `master`（+ release 分支如存在） | 通常否 |
| `dev-*` | `master` 或 `default_branch` | 询问 |
| 其他 | 需明确指定 | 必须询问 |

## 操作前检查清单

执行任何操作前：
1. 运行 `branch_context.py` 获取仓库上下文
2. 检查 `supported: true` 再调用 MCP
3. 检查 `repo_state` → dirty 时警告
4. fix 类型：确认 `from_tag` 存在于 recent_tags
5. dev/release 类型：确认 `create_from` 源分支存在
6. 检查分支名与远程分支是否冲突

## 交互确认触发条件

| 场景 | 确认 |
|------|------|
| Dirty repo | "存在未提交更改。是否继续？" |
| 目标分支不明确 | "要合并到哪个分支？" |
| 分支已存在 | "分支已存在。使用现有分支还是创建新的？" |
| 分支名冲突 | 显示 `--suggest` 建议的替代名称 |
| Tag 未找到 | 显示 recent_tags 请用户选择 |
| 未提供 create_from | 显示可用分支列表 → 请用户选择 |
| 源分支未推送 | "源分支未推送。需要先推送吗？" |

## 常见错误恢复

| 错误 | 恢复方式 |
|------|---------|
| "tag not found" | 显示 `recent_tags` 列表 |
| "branch exists" | 询问：使用现有或重命名 |
| "unsupported host" | 停止 + 列出支持的主机 |
| "missing create_from" | 显示 `local_branches` + `main_branch` → 询问 |
| "missing from_tag" | 显示 `recent_tags` → 请用户选择 |
| 名称冲突 | 使用 `--suggest` 获取替代 |
| 本地 checkout 失败 | 解释原因 + 建议修复方案 |

## Feature-Release 分支配对示例

```
feature_payment-20260326 → 匹配 → release-20260326
feature-auth-20260325 → 匹配 → release-20260325
feature-payment → 无匹配 → 回退到 master
```

技能通过解析分支名中的日期标识符来寻找匹配的分支配对。
