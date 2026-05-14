#!/usr/bin/env python3
"""Minimal MCP-over-HTTP client for internal Yapi services.

Use this when native yapi-mcp tools are unavailable in the current session,
but a Yapi MCP HTTP endpoint and token are still usable.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


EXTRANET_BASE_URL = (
    "http://api-mcp.myhexin.com/api/b2cweb-fe-vscode-plugin/yapi-mcp/http"
)
INTRANET_BASE_URL = "http://10.217.161.5/mcp-server/yapi-mcp/http"
# 内/外网由用户决定，模型不应静默选择。
DEFAULT_PROTOCOL_VERSION = "2025-03-26"


import re as _re

# URL 路径特征：所有 yapi-mcp HTTP 端点的 URL 都包含此片段，
# 用来匹配 MCP 配置条目，不依赖 server key 名称。
_URL_FINGERPRINT = "yapi-mcp/http"


def _claude_config_path() -> Path:
    """~/.claude.json 的跨平台定位；尊重 CLAUDE_CONFIG_DIR 覆写。"""
    override = os.environ.get("CLAUDE_CONFIG_DIR")
    if override:
        return Path(override) / ".claude.json"
    return Path.home() / ".claude.json"


def _normalize_path(p: str) -> str:
    """规范化路径以便比较：统一正斜杠、去尾斜杠；Windows 下额外小写。"""
    q = p.replace("\\", "/").rstrip("/")
    if os.name == "nt":
        q = q.lower()
    return q


def _extract_from_url(url: str) -> Tuple[Optional[str], Optional[str]]:
    """从包含 yapi_token 查询参数的 URL 中提取 (base_url, token)。

    base_url 已剥离 yapi_token 参数。
    """
    parsed = urllib.parse.urlparse(url)
    pairs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    token: Optional[str] = None
    remaining = []
    for k, v in pairs:
        if k == "yapi_token" and not token:
            token = v
        else:
            remaining.append((k, v))
    base = urllib.parse.urlunparse(
        parsed._replace(query=urllib.parse.urlencode(remaining))
    )
    return base or None, token or None


def _match_url_in_object(servers: Any) -> Optional[str]:
    """在 mcpServers 对象（Claude Code / Cursor 格式）中按 URL 特征匹配。"""
    if not isinstance(servers, dict):
        return None
    for _key, entry in servers.items():
        if isinstance(entry, dict):
            url = entry.get("url", "")
            if isinstance(url, str) and _URL_FINGERPRINT in url:
                return url
    return None


def _match_url_in_array(servers: Any) -> Optional[str]:
    """在 mcpServers 数组（Trae 格式）中按 URL 特征匹配。"""
    if not isinstance(servers, list):
        return None
    for entry in servers:
        if isinstance(entry, dict):
            url = entry.get("url", "")
            if isinstance(url, str) and _URL_FINGERPRINT in url:
                return url
    return None


def _discover_from_claude_json() -> Tuple[Optional[str], Optional[str]]:
    """从 ~/.claude.json 自动发现 yapi-mcp 的 base_url 与 token。

    按 URL 路径特征（yapi-mcp/http）匹配，不依赖 server key 名称。
    优先级：当前 cwd 所属项目 > 顶层 mcpServers > 任意项目。
    """
    cfg_path = _claude_config_path()
    if not cfg_path.exists():
        return None, None
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    except Exception:
        return None, None

    # 1. 当前项目配置优先
    projects = cfg.get("projects") or {}
    cwd_norm = _normalize_path(os.getcwd())
    if isinstance(projects, dict):
        for proj_path, proj_cfg in projects.items():
            if not isinstance(proj_cfg, dict):
                continue
            key_norm = _normalize_path(str(proj_path))
            if key_norm and (cwd_norm == key_norm or cwd_norm.startswith(key_norm + "/")):
                url = _match_url_in_object(proj_cfg.get("mcpServers") or {})
                if url:
                    return _extract_from_url(url)

    # 2. 顶层 mcpServers
    url = _match_url_in_object(cfg.get("mcpServers") or {})
    if url:
        return _extract_from_url(url)

    # 3. 任意项目的 mcpServers
    if isinstance(projects, dict):
        for _proj_path, proj_cfg in projects.items():
            if not isinstance(proj_cfg, dict):
                continue
            url = _match_url_in_object(proj_cfg.get("mcpServers") or {})
            if url:
                return _extract_from_url(url)

    return None, None


def _user_data_base_dirs() -> list[Path]:
    """VS Code / Trae 等 Electron 系 IDE 的用户数据根目录，跨平台。

    Windows: %APPDATA%
    macOS:   ~/Library/Application Support
    Linux:   $XDG_CONFIG_HOME 或 ~/.config
    """
    home = Path.home()
    bases: list[Path] = []
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            bases.append(Path(appdata))
    elif sys.platform == "darwin":
        bases.append(home / "Library" / "Application Support")
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        bases.append(Path(xdg) if xdg else home / ".config")
    return bases


def _product_user_mcp_paths(products: tuple[str, ...]) -> list[Path]:
    """给定产品目录名列表（如 ("Trae", "Trae CN")），返回 `<base>/<product>/User/mcp.json` 列表。"""
    paths: list[Path] = []
    for base in _user_data_base_dirs():
        for product in products:
            paths.append(base / product / "User" / "mcp.json")
    return paths


def _trae_global_config_paths() -> list[Path]:
    """Trae / Trae CN 的用户级（全局）mcp.json 路径。"""
    return _product_user_mcp_paths(("Trae", "Trae CN"))


def _vscode_global_config_paths() -> list[Path]:
    """VS Code / VS Code Insiders / VSCodium 的用户级（全局）mcp.json 路径。"""
    return _product_user_mcp_paths(("Code", "Code - Insiders", "VSCodium"))


def _discover_from_ide_configs() -> Tuple[Optional[str], Optional[str]]:
    """从 Trae / Cursor / VS Code / Codex 等 IDE 配置中发现 token。

    按 URL 路径特征（yapi-mcp/http）匹配，兼容各 IDE 不同的配置格式。
    """
    cwd = Path.cwd()

    # Trae: 项目级 .trae/mcp.json + 用户级（全局）User/mcp.json
    # mcpServers 兼容数组（旧文档）与对象（实测 Trae Windows 版）两种格式。
    trae_candidates = [cwd / ".trae" / "mcp.json", *_trae_global_config_paths()]
    for trae_cfg in trae_candidates:
        if trae_cfg.exists():
            try:
                cfg = json.loads(trae_cfg.read_text(encoding="utf-8"))
                servers = cfg.get("mcpServers")
                url = _match_url_in_object(servers) or _match_url_in_array(servers)
                if url:
                    return _extract_from_url(url)
            except Exception:
                pass

    # Cursor: .cursor/mcp.json — mcpServers 为对象（项目级 + 用户级）
    for cursor_cfg in [cwd / ".cursor" / "mcp.json", Path.home() / ".cursor" / "mcp.json"]:
        if cursor_cfg.exists():
            try:
                cfg = json.loads(cursor_cfg.read_text(encoding="utf-8"))
                url = _match_url_in_object(cfg.get("mcpServers") or {})
                if url:
                    return _extract_from_url(url)
            except Exception:
                pass

    # VS Code / Insiders / VSCodium：项目级 .vscode/mcp.json + 用户级全局 mcp.json
    # VS Code 使用 "servers"；但某些版本 / 用户配置也见过 "mcpServers"，两者都试。
    vscode_candidates = [cwd / ".vscode" / "mcp.json", *_vscode_global_config_paths()]
    for vscode_cfg in vscode_candidates:
        if vscode_cfg.exists():
            try:
                cfg = json.loads(vscode_cfg.read_text(encoding="utf-8"))
                url = (
                    _match_url_in_object(cfg.get("servers") or {})
                    or _match_url_in_object(cfg.get("mcpServers") or {})
                )
                if url:
                    return _extract_from_url(url)
            except Exception:
                pass

    # Codex: ~/.codex/config.toml — TOML 格式，用正则提取避免依赖
    codex_cfg = Path.home() / ".codex" / "config.toml"
    if codex_cfg.exists():
        try:
            text = codex_cfg.read_text(encoding="utf-8")
            for match in _re.finditer(
                r'url\s*=\s*"([^"]*' + _re.escape("yapi-mcp/http") + r'[^"]*)"',
                text,
            ):
                return _extract_from_url(match.group(1))
        except Exception:
            pass

    return None, None


def _discover_token() -> Tuple[Optional[str], Optional[str]]:
    """多 IDE 配置源统一 token 发现。

    搜索优先级：~/.claude.json → .trae/mcp.json → .cursor/mcp.json
    → .vscode/mcp.json → ~/.codex/config.toml。
    按 URL 路径特征 yapi-mcp/http 匹配，不依赖 server key 名称。
    """
    base, token = _discover_from_claude_json()
    if token:
        return base, token
    return _discover_from_ide_configs()


class McpHttpClient:
    def __init__(
        self,
        *,
        base_url: str,
        yapi_token: str,
        timeout: float,
        protocol_version: str,
    ) -> None:
        self.timeout = timeout
        self.url = self._build_url(base_url, yapi_token)
        self._request_id = 1
        self._initialize(protocol_version)

    @staticmethod
    def _build_url(base_url: str, yapi_token: str) -> str:
        params = {"yapi_token": yapi_token}
        parsed = urllib.parse.urlparse(base_url)
        query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        query.extend(params.items())
        new_query = urllib.parse.urlencode(query)
        return urllib.parse.urlunparse(parsed._replace(query=new_query))

    def _next_id(self) -> int:
        request_id = self._request_id
        self._request_id += 1
        return request_id

    def _post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.url,
            data=data,
            headers={
                "Accept": "application/json, text/event-stream",
                "Content-Type": "application/json; charset=utf-8",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            body = response.read().decode("utf-8").strip()
        if not body:
            return {}
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return {"raw": body}

    def _initialize(self, protocol_version: str) -> None:
        self._post(
            {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "initialize",
                "params": {
                    "protocolVersion": protocol_version,
                    "capabilities": {},
                    "clientInfo": {
                        "name": "yapi-mcp-http",
                        "version": "1.0",
                    },
                },
            }
        )
        self._post(
            {
                "jsonrpc": "2.0",
                "method": "notifications/initialized",
                "params": {},
            }
        )

    def tools_list(self) -> Dict[str, Any]:
        return self._post(
            {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "tools/list",
                "params": {},
            }
        )

    def tool_call(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        return self._post(
            {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments,
                },
            }
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Call internal Yapi MCP tools over HTTP."
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help=(
            "MCP HTTP base URL. 未指定时按此优先级回退："
            "YAPI_MCP_BASE_URL 环境变量 → ~/.claude.json 里 yapi-mcp 的 url "
            f"→ 外网默认 {EXTRANET_BASE_URL}"
        ),
    )
    parser.add_argument(
        "--token-env",
        default="YAPI_MCP_TOKEN",
        help="Environment variable containing the Yapi token",
    )
    parser.add_argument(
        "--yapi-token",
        help="Yapi token override. Prefer using --token-env instead.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="HTTP timeout in seconds",
    )
    parser.add_argument(
        "--protocol-version",
        default=DEFAULT_PROTOCOL_VERSION,
        help=f"MCP protocol version (default: {DEFAULT_PROTOCOL_VERSION})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("tools-list", help="List available tools")

    tool_call = subparsers.add_parser("call", help="Call a Yapi MCP tool")
    tool_call.add_argument("--tool", required=True, help="Tool name")
    tool_call.add_argument(
        "--args-json",
        default="{}",
        help="Tool arguments as inline JSON",
    )
    tool_call.add_argument(
        "--args-file",
        help="Path to a JSON file containing tool arguments",
    )

    return parser.parse_args()


_REPLACEMENT_CHAR = "\ufffd"


def _scan_replacement_char(value: Any, path: str = "$") -> Optional[str]:
    """递归检查 JSON 结构里是否出现 U+FFFD（Unicode 替换字符）。

    出现意味着某一层解码失败被替换成占位符，继续发送会把乱码永久写进 YAPI。
    返回第一个命中字段的 JSON 路径；未命中返回 None。
    """
    if isinstance(value, str):
        if _REPLACEMENT_CHAR in value:
            return path
        return None
    if isinstance(value, dict):
        for k, v in value.items():
            hit = _scan_replacement_char(v, f"{path}.{k}")
            if hit is not None:
                return hit
        return None
    if isinstance(value, list):
        for i, v in enumerate(value):
            hit = _scan_replacement_char(v, f"{path}[{i}]")
            if hit is not None:
                return hit
        return None
    return None


def load_arguments(args_json: str, args_file: str | None) -> Dict[str, Any]:
    if args_file:
        with open(args_file, "r", encoding="utf-8") as handle:
            parsed = json.load(handle)
    else:
        parsed = json.loads(args_json)
    # 仅 Windows 下做 U+FFFD 拦截：根因是 ANSI 代码页把 UTF-8 命令行转成 GBK，
    # Mac/Linux 的 argv 走 UTF-8 locale 不会无故引入 U+FFFD。
    if sys.platform == "win32":
        corrupted_path = _scan_replacement_char(parsed)
        if corrupted_path is not None:
            source = "--args-file" if args_file else "--args-json"
            raise SystemExit(
                json.dumps(
                    {
                        "error": "encoding_corruption",
                        "message": (
                            f"参数 {corrupted_path} 处检测到 U+FFFD（Unicode 替换字符），"
                            "说明命令行编码已经丢失，继续发送会把乱码永久写进 YAPI。"
                        ),
                        "source": source,
                        "hint": (
                            "几乎总是 Windows cmd/PowerShell 的 ANSI 代码页把 UTF-8 命令行"
                            "转成 GBK 导致。改用 --args-file 传 UTF-8 JSON 文件可绕过；或在"
                            "启动 Python 前设置 PYTHONUTF8=1 / chcp 65001。"
                        ),
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
    return parsed


def _recover_argv_on_windows() -> None:
    """Windows 下用 GetCommandLineW + CommandLineToArgvW 还原 Unicode argv。

    大多数情况下 CPython 的 wmain 入口已经正确拿到宽字符 argv，本函数是无副作用
    覆写；极少数宿主（旧 mintty、CreateProcessA 链路）会把 argv 预先 ANSI 化，
    此时重新从 Win32 API 读一次命令行可能还原。任何异常都静默回退，最终若仍含
    U+FFFD 会被 load_arguments 的检测拦下，不会误写进 YAPI。

    Mac/Linux 直接 early-return，不导入 ctypes，零副作用。
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes
        from ctypes import wintypes

        GetCommandLineW = ctypes.windll.kernel32.GetCommandLineW
        GetCommandLineW.argtypes = []
        GetCommandLineW.restype = wintypes.LPCWSTR

        CommandLineToArgvW = ctypes.windll.shell32.CommandLineToArgvW
        CommandLineToArgvW.argtypes = [
            wintypes.LPCWSTR,
            ctypes.POINTER(ctypes.c_int),
        ]
        CommandLineToArgvW.restype = ctypes.POINTER(wintypes.LPWSTR)

        argc = ctypes.c_int(0)
        argv_w = CommandLineToArgvW(GetCommandLineW(), ctypes.byref(argc))
        if not argv_w or argc.value <= 0:
            return
        try:
            recovered = [argv_w[i] for i in range(argc.value)]
        finally:
            ctypes.windll.kernel32.LocalFree(argv_w)

        # 长度必须一致才覆写，避免 Win32 解析与 Python 解析分词不同导致错位。
        if len(recovered) == len(sys.argv):
            sys.argv = recovered
    except Exception:
        return


def main() -> int:
    # Windows 默认终端编码为 GBK，遇到非 GBK 字符（如 \xa0）会崩溃。
    # 强制 stdout/stderr 使用 UTF-8，确保中文 JSON 正常输出。
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")
        # 尝试用 Win32 API 还原 Unicode argv，抵御上游 ANSI 转码链路。
        _recover_argv_on_windows()

    args = parse_args()

    discovered_base, discovered_token = _discover_token()

    yapi_token = (
        args.yapi_token
        or os.environ.get(args.token_env)
        or discovered_token
    )
    if not yapi_token:
        searched = [
            str(_claude_config_path()),
            ".trae/mcp.json",
            *[str(p) for p in _trae_global_config_paths()],
            ".cursor/mcp.json",
            str(Path.home() / ".cursor" / "mcp.json"),
            ".vscode/mcp.json",
            *[str(p) for p in _vscode_global_config_paths()],
            str(Path.home() / ".codex" / "config.toml"),
        ]
        print(
            "Missing Yapi token. 任选其一：\n"
            f"  1) 设置环境变量 {args.token_env}\n"
            "  2) 命令行传 --yapi-token <token>\n"
            "  3) 在以下任一 MCP 配置文件中添加 yapi-mcp 配置"
            "（URL 中需包含 yapi_token 查询参数）：\n"
            + "\n".join(f"     - {p}" for p in searched),
            file=sys.stderr,
        )
        return 2

    base_url = (
        args.base_url
        or os.environ.get("YAPI_MCP_BASE_URL")
        or discovered_base
        or EXTRANET_BASE_URL
    )

    try:
        client = McpHttpClient(
            base_url=base_url,
            yapi_token=yapi_token,
            timeout=args.timeout,
            protocol_version=args.protocol_version,
        )
        if args.command == "tools-list":
            result = client.tools_list()
        else:
            tool_args = load_arguments(args.args_json, args.args_file)
            result = client.tool_call(args.tool, tool_args)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(
            json.dumps(
                {
                    "error": "http_error",
                    "status": exc.code,
                    "reason": exc.reason,
                    "body": body,
                },
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        # 连接级失败（DNS / 超时 / 网络不可达），非 HTTP 响应错误。
        # 不自动切换端点——提示用户可尝试另一侧（外/内网）地址。
        reason = getattr(exc, "reason", exc)
        on_intranet = INTRANET_BASE_URL.split("//", 1)[-1].split("/", 1)[0] in base_url
        suggest_url = EXTRANET_BASE_URL if on_intranet else INTRANET_BASE_URL
        suggest_label = "外网" if on_intranet else "内网"
        print(
            json.dumps(
                {
                    "error": "connection_error",
                    "base_url": base_url,
                    "reason": str(reason),
                    "hint": (
                        f"连接 {base_url} 失败。若你当前处于{suggest_label}环境，"
                        f"可改用 --base-url {suggest_url} "
                        f"或设置 YAPI_MCP_BASE_URL={suggest_url} 后重试。"
                        "脚本不会自动切换，请按实际网络环境确认。"
                    ),
                },
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1
    except Exception as exc:  # pragma: no cover - defensive CLI handling
        print(
            json.dumps(
                {
                    "error": "runtime_error",
                    "message": str(exc),
                },
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
