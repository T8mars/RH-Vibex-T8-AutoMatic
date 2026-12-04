#!/usr/bin/env python3
"""
By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Safe local installer for ZhenZhen AI (真真AI) MCP server (`https://www.zzai.app/mcp`).
Writes ONLY to the user's local Agent MCP config file (never into a Git repository).

Supported clients:
  - antigravity  (~/.gemini/config/mcp_config.json)
  - cursor       (~/.cursor/mcp.json)
  - claude-code  (prints/runs `claude mcp add`)
  - codex        (prints/runs `codex mcp add` using env var ZZAI_AGENT_TOKEN)
  - stdio-json   (prints generic mcp-remote stdio JSON snippet)
"""

import argparse
import json
import os
import subprocess
from pathlib import Path

DEFAULT_MCP_URL = "https://www.zzai.app/mcp"


def load_json_safe(path: Path) -> dict:
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    return json.loads(raw)


def install_json_config(config_path: Path, server_name: str, url_key: str, mcp_url: str, token: str | None):
    config_path.parent.mkdir(parents=True, exist_ok=True)
    data = load_json_safe(config_path)
    servers = data.setdefault("mcpServers", {})
    entry = {url_key: mcp_url}
    if token:
        entry["headers"] = {"Authorization": f"Bearer {token}"}
    servers[server_name] = entry
    config_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    auth_mode = "Bearer Agent Token (redacted)" if token else "OAuth / no static header yet"
    print(f"[INSTALLED] {config_path} -> mcpServers.{server_name} ({url_key}={mcp_url}, auth={auth_mode})")


def main():
    parser = argparse.ArgumentParser(description="Install ZhenZhen AI (真真AI) MCP into your local AI Agent client")
    parser.add_argument(
        "--client",
        default="antigravity",
        choices=["antigravity", "cursor", "claude-code", "codex", "stdio-json"],
        help="Target AI Agent client",
    )
    parser.add_argument("--name", default="zzai", help="MCP server alias (default: zzai)")
    parser.add_argument("--url", default=DEFAULT_MCP_URL, help=f"MCP Streamable HTTP endpoint (default: {DEFAULT_MCP_URL})")
    parser.add_argument("--token", default=None, help="ZhenZhen AI Agent Token from https://www.zzai.app/console/agent-connect (or set ZZAI_AGENT_TOKEN env var)")
    parser.add_argument("--execute", action="store_true", help="For claude-code/codex: actually execute CLI command instead of just printing it")
    args = parser.parse_args()

    token = (args.token or os.environ.get("ZZAI_AGENT_TOKEN") or "").strip() or None
    home = Path.home()

    if args.client == "antigravity":
        install_json_config(home / ".gemini" / "config" / "mcp_config.json", args.name, "serverUrl", args.url, token)
    elif args.client == "cursor":
        install_json_config(home / ".cursor" / "mcp.json", args.name, "url", args.url, token)
    elif args.client == "claude-code":
        cmd = ["claude", "mcp", "add", "--scope", "user", "--transport", "http", args.name, args.url]
        if token:
            cmd += ["--header", f"Authorization: Bearer {token}"]
        if args.execute:
            subprocess.run(cmd, check=True)
            print("[INSTALLED] Claude Code MCP server added.")
        else:
            redacted = ["Authorization: Bearer <YOUR_ZZAI_API_KEY>" if "Bearer " in x else x for x in cmd]
            print("Run this command in your terminal:")
            print("  " + " ".join(redacted))
    elif args.client == "codex":
        cmd = ["codex", "mcp", "add", args.name, "--url", args.url, "--bearer-token-env-var", "ZZAI_AGENT_TOKEN"]
        if args.execute:
            subprocess.run(cmd, check=True)
            print("[INSTALLED] Codex MCP server added (reads ZZAI_AGENT_TOKEN env var).")
        else:
            print("Set ZZAI_AGENT_TOKEN in your environment, then run:")
            print("  " + " ".join(cmd))
    elif args.client == "stdio-json":
        snippet = {
            "mcpServers": {
                args.name: {
                    "command": "npx",
                    "args": ["-y", "mcp-remote@latest", args.url, "--header", "Authorization:${AUTH_HEADER}"],
                    "env": {"AUTH_HEADER": "Bearer YOUR_ZZAI_API_KEY"},
                }
            }
        }
        print(json.dumps(snippet, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
