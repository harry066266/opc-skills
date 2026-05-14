# HTTP Fallback — opc-branch-management

当前会话没有 `code-manager` MCP 工具时的兜底方案。

## 前置条件

- 环境变量 `PAAS_MCP_ACCESS_TOKEN` 已设置
- `paas.myhexin.com` 可访问

## 用法

```bash
# 创建 feature 分支
python3 scripts/paas_mcp_http.py call \
  --server code-manager \
  --tool code_fork_feature \
  --args-json '{"gitlab_url":"http://gitlab.myhexin.com/group/project.git","branch_name":"feature-NEWS-18876"}'

# 创建外网 feature 分支
python3 scripts/paas_mcp_http.py call \
  --server code-manager \
  --tool code_outer_fork_feature \
  --args-json '{"gitlab_url":"http://gitlab-outer.myhexin.com/group/project.git","branch_name":"feature-NEWS-18876"}'

# 列出分支
python3 scripts/paas_mcp_http.py call \
  --server code-manager \
  --tool code_list_branch \
  --args-json '{"gitlab_url":"http://gitlab.myhexin.com/group/project.git"}'

# 合并分支
python3 scripts/paas_mcp_http.py call \
  --server code-manager \
  --tool code_merge_branch \
  --args-json '{"gitlab_url":"http://gitlab.myhexin.com/group/project.git","branch":"feature-xxx","target_branch":"master"}'

# 创建 fix 分支
python3 scripts/paas_mcp_http.py call \
  --server code-manager \
  --tool code_fork_fix \
  --args-json '{"gitlab_url":"http://gitlab.myhexin.com/group/project.git","branch_name":"fix-xxx","from_tag":"v1.0.0"}'
```

## 注意

- 内网 GitLab 使用 `code_*` 系列工具，外网使用 `code_outer_*` 系列
- 工具顺序与原生 MCP 保持一致
- 不要在用户可见输出里暴露 token
