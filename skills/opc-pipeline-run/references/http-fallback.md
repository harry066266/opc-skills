# HTTP Fallback — opc-pipeline-run

当前会话没有 `cicd` MCP 工具时的兜底方案。

## 前置条件

- `opc-state` 已缓存 `paas_mcp_access_token`，或环境变量 `PAAS_MCP_ACCESS_TOKEN` 已设置
- `paas.myhexin.com` 可访问

## Token 读取顺序

1. 先读取 `opc-state` 中的 `paas_mcp_access_token`
2. 若状态为空，再读取环境变量 `PAAS_MCP_ACCESS_TOKEN`
3. 若从环境变量拿到值，先通过 `opc-state` 写回状态，再继续执行
4. 若两个来源都没有，立即停止，并说明 HTTP fallback 当前不可用

## 状态同步约定

- `opc-state` 只缓存可复用的 token 值，不改变其来源语义
- 对用户可见的输出里，只说明 token 来自 `state` 或 `environment`
- 不在命令示例、终端摘要或最终回复中回显 token 原文

## 用法

```bash
# 查询应用流水线列表
python3 scripts/paas_mcp_http.py call \
  --server cicd \
  --tool application_get_pipelines \
  --args-json '{"app_id":48291}'

# 触发流水线运行（分支模式）
python3 scripts/paas_mcp_http.py call \
  --server cicd \
  --tool pipelines_run_pipeline \
  --args-json '{"pipelineId":1932,"programBranch":{"program":"my-app","branch":"feature-xxx"}}'

# 触发流水线运行（版本模式）
python3 scripts/paas_mcp_http.py call \
  --server cicd \
  --tool pipelines_run_pipeline \
  --args-json '{"pipelineId":1932,"programVersion":{"program":"my-app","version":"20260323.12"}}'

# 回读运行状态
python3 scripts/paas_mcp_http.py call \
  --server cicd \
  --tool pipelines_get_run \
  --args-json '{"pipeline_history_id":12345}'

# 查询部署信息
python3 scripts/paas_mcp_http.py call \
  --server cicd \
  --tool pipelines_get_deploy_info \
  --args-json '{"pipeline_history_id":12345}'
```

## 注意

- fallback 前先确认 token 来源是否可用，并记录为 `state` 或 `environment`
- 如果 token 仅存在于 environment，先同步到 `opc-state` 再发请求
- 触发后必须立即回读状态
- 工具顺序与原生 MCP 保持一致
- 不要在用户可见输出里暴露 token
