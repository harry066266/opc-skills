#!/usr/bin/env python3
"""Minimal MCP-over-HTTP client for internal PaaS services.

Use this only when native PaaS MCP tools are unavailable in the current session.
The access token is read from PAAS_MCP_ACCESS_TOKEN by default.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from typing import Any, Dict


DEFAULT_BASE_URL = "http://paas.myhexin.com/mcp"
DEFAULT_PROTOCOL_VERSION = "2025-03-26"


class McpHttpClient:
    def __init__(
        self,
        *,
        base_url: str,
        server: str,
        access_token: str,
        timeout: float,
        protocol_version: str,
    ) -> None:
        self.timeout = timeout
        self.url = self._build_url(base_url, server, access_token)
        self._request_id = 1
        self._initialize(protocol_version)

    @staticmethod
    def _build_url(base_url: str, server: str, access_token: str) -> str:
        params = {"name": server, "access_token": access_token}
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
                "Content-Type": "application/json",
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
                        "name": "paas-mcp-http",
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
        description="Call internal PaaS MCP servers over HTTP."
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help=f"MCP HTTP base URL (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--token-env",
        default="PAAS_MCP_ACCESS_TOKEN",
        help="Environment variable containing the MCP access token",
    )
    parser.add_argument(
        "--access-token",
        help="Access token override. Prefer using --token-env instead.",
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

    tools_list = subparsers.add_parser("tools-list", help="List tools for a server")
    tools_list.add_argument("--server", required=True, help="Server name")

    tool_call = subparsers.add_parser("call", help="Call a tool on a server")
    tool_call.add_argument("--server", required=True, help="Server name")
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


def load_arguments(args_json: str, args_file: str | None) -> Dict[str, Any]:
    if args_file:
        with open(args_file, "r", encoding="utf-8") as handle:
            return json.load(handle)
    return json.loads(args_json)


def main() -> int:
    args = parse_args()
    access_token = args.access_token or os.environ.get(args.token_env)
    if not access_token:
        print(
            f"Missing access token. Set {args.token_env} or pass --access-token.",
            file=sys.stderr,
        )
        return 2

    try:
        client = McpHttpClient(
            base_url=args.base_url,
            server=args.server,
            access_token=access_token,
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
