# MCP Setup for opc-pipeline-run

## Required MCP

- `cicd` — Trigger and monitor pipeline runs on the company CICD platform

## Configuration

### MCP URL Format

```
http://paas.myhexin.com/mcp?name=cicd&access_token=<PAAS_ACCESS_TOKEN>
```

**Note:** Use the team's shared token when available. Do not hardcode personal tokens.

---

## Claude Code Configuration

File: `~/.claude.json`

```json
{
  "mcpServers": {
    "cicd": {
      "type": "http",
      "url": "http://paas.myhexin.com/mcp?name=cicd&access_token=<PAAS_ACCESS_TOKEN>"
    }
  }
}
```

---

## Codex Configuration

File: `~/.codex/config.toml`

```toml
[mcp_servers.cicd]
url = "http://paas.myhexin.com/mcp?name=cicd&access_token=<PAAS_ACCESS_TOKEN>"
```

---

## Acceptance Criteria

### Confirm cicd MCP is available

The MCP is available if you can see these tools in your session:

**Core tools (must be available):**
- `mcp__cicd__application_get_pipelines` — Query pipeline list by app_id
- `mcp__cicd__pipelines_run_pipeline` — Trigger pipeline run
- `mcp__cicd__pipelines_get_run` — Read run status

**Optional tools:**
- `mcp__cicd__pipelines_get_deploy_info` — Query deployment targets
- `mcp__cicd__pipelines_get_build_log_by_step` — Get build logs by step

### Verification Method

1. Try calling `application_get_pipelines` with any app_id (e.g., "1")
2. If it returns results instead of an error, MCP is available
3. If it returns "tool not found" or similar, MCP is not configured

---

## Troubleshooting

### Problem 1: Tools not visible at all

**Symptoms:** No `mcp__cicd__` tools appear when typing

**Check:**
1. Confirm `~/.claude.json` or `~/.codex/config.toml` exists and format is correct
2. Confirm JSON/TOML syntax is correct (no extra commas, matching quotes)
3. Confirm `access_token` is replaced with a real token (not a placeholder)
4. Restart Claude Code or Codex session (config changes require restart)

### Problem 2: Tools visible but calls fail with auth error

**Symptoms:** Tool names are visible but calls return 401 or authentication error

**Check:**
1. Confirm token is valid and not expired
2. Contact tech lead for a valid access_token
3. Confirm token has cicd permissions

### Problem 3: Tools visible but return "tool not found"

**Symptoms:** Tool names appear in autocomplete but calls fail with "tool not found"

**Possible causes:**
1. MCP server not started or tool not registered
2. Token has insufficient permissions

**Handling:**
1. Contact platform admin to confirm cicd MCP status
2. Confirm token has access to this MCP

### Problem 4: Returns "Invalid URL" or connection timeout

**Check:**
1. Confirm you can access `paas.myhexin.com` from company intranet
2. Confirm no VPN or proxy is blocking requests
3. Confirm access_token is spelled correctly

---

## Getting Access Token

### Method 1: Ask the tech lead

Contact your team's technical lead for the team's shared access_token.

### Method 2: Via the platform

1. Log in to PaaS platform https://paas.myhexin.com
2. Go to Personal Settings or API Settings
3. Generate or view access_token

### Method 3: From existing configuration

If a teammate has configured it already, you can reference their config file for the token format (ask the colleague directly — do not read their config file without permission).

---

## Summary

When `cicd` MCP is unavailable:
1. Check whether `opc-state` already contains `paas_mcp_access_token`
2. If not, check whether local environment provides `PAAS_MCP_ACCESS_TOKEN`
3. If a token is available from environment, sync it into `opc-state` and use HTTP fallback
4. If neither source has a token, stop the triggering flow and explain that fallback is unavailable
5. Direct the user to this document for MCP setup when they want the primary route restored
