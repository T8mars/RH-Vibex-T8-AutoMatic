#!/usr/bin/env python3
"""
By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Safe local installer & connectivity verifier for ZhenZhen AI (真真AI / ZZAI) MCP server.
Writes ONLY to the user's local Agent MCP config file (never into a Git repository).

Supported clients:
  - antigravity  (~/.gemini/config/mcp_config.json)
  - cursor       (~/.cursor/mcp.json)
  - claude-code  (prints/runs `claude mcp add`)
  - codex        (prints/runs `codex mcp add` using env var ZZAI_AGENT_TOKEN)
  - gemini-cli   (prints/runs `gemini mcp add`)
  - stdio-json   (prints generic mcp-remote stdio JSON snippet, e.g. OpenClaw/Claude Desktop)
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_MCP_URL = "https://www.zzai.app/mcp"
MIRROR_MCP_URL = "https://api.seedance.nz/mcp"


def configure_stdout():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def quote_cli_arg(arg: str) -> str:
    if any(ch in arg for ch in (' ', '\t', '"', "'", ':', '$')):
        escaped = arg.replace('"', '\\"')
        return f'"{escaped}"'
    return arg


def format_cmd(cmd: list[str]) -> str:
    return " ".join(quote_cli_arg(part) for part in cmd)


def load_json_safe(path: Path) -> dict:
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise SystemExit(f"ERROR: Existing JSON config is malformed ({path}): {e}")
    if not isinstance(data, dict):
        raise SystemExit(f"ERROR: Existing JSON config root must be an object ({path}).")
    return data


def atomic_write_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        bak = path.with_suffix(path.suffix + ".bak")
        shutil.copy2(path, bak)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def install_json_config(
    config_path: Path,
    server_name: str,
    url_key: str,
    mcp_url: str,
    token: str | None,
    clear_token: bool = False,
):
    data = load_json_safe(config_path)
    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise SystemExit(f"ERROR: `mcpServers` in {config_path} must be a JSON object.")

    existing = servers.get(server_name)
    entry = dict(existing) if isinstance(existing, dict) else {}

    # Normalize URL key (clean up legacy/alternate key to prevent duplicates)
    alt_key = "serverUrl" if url_key == "url" else "url"
    entry.pop(alt_key, None)
    entry[url_key] = mcp_url

    if clear_token:
        headers = entry.get("headers")
        if isinstance(headers, dict):
            headers.pop("Authorization", None)
            if not headers:
                entry.pop("headers", None)
    elif token:
        headers = dict(entry.get("headers") or {})
        headers["Authorization"] = f"Bearer {token}"
        entry["headers"] = headers

    servers[server_name] = entry
    atomic_write_json(config_path, data)

    has_auth = isinstance(entry.get("headers"), dict) and "Authorization" in entry["headers"]
    auth_mode = "Bearer Agent Token (redacted)" if has_auth else "OAuth / no static header yet"
    print(f"[INSTALLED] {config_path} -> mcpServers.{server_name} ({url_key}={mcp_url}, auth={auth_mode})")


def run_cli_command(cmd: list[str], label: str):
    exe = shutil.which(cmd[0])
    if not exe:
        raise SystemExit(
            f"ERROR: `{cmd[0]}` executable not found in PATH. Install {label} CLI first, "
            f"or run manually:\n  {format_cmd(cmd)}"
        )
    resolved_cmd = [exe] + cmd[1:]
    try:
        subprocess.run(resolved_cmd, check=True)
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"ERROR: {label} CLI returned exit code {e.returncode}.")


def verify_mcp_endpoint(mcp_url: str, token: str | None, timeout: int = 15) -> bool:
    """Send a lightweight, zero-cost MCP `initialize` JSON-RPC probe."""
    payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "zzai-mcp-installer", "version": "1.0.0"},
            },
        }
    ).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "RH-Vibex-T8-AutoMatic/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(mcp_url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            print(f"[VERIFY OK] {mcp_url} reachable (HTTP {status}; token={'provided' if token else 'none'}).")
            return True
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            if token:
                print(
                    f"[VERIFY WARN] {mcp_url} reachable (HTTP {e.code}), but the provided token was rejected.\n"
                    "  -> Confirm you created an MCP **Agent Token** at https://www.zzai.app/console/agent-connect\n"
                    "     (NOT a standard `/v1/responses` `sk-...` REST API key)."
                )
            else:
                print(
                    f"[VERIFY OK] {mcp_url} reachable (HTTP {e.code} auth required as expected without a token).\n"
                    "  -> Complete OAuth login in your client's MCP panel, OR re-run with `--token` / `--prompt-token`."
                )
            return True
        print(f"[VERIFY WARN] {mcp_url} returned HTTP {e.code}: {e.reason}")
        return False
    except Exception as e:
        print(
            f"[VERIFY FAIL] Could not reach {mcp_url}: {e}\n"
            f"  -> If blocked by network/DNS, try the official mirror: `--url {MIRROR_MCP_URL}`"
        )
        return False


def main():
    configure_stdout()
    parser = argparse.ArgumentParser(
        description="Install & verify ZhenZhen AI (真真AI) MCP into your local AI Agent client"
    )
    parser.add_argument(
        "--client",
        default="antigravity",
        choices=["antigravity", "cursor", "claude-code", "codex", "gemini-cli", "stdio-json"],
        help="Target AI Agent client",
    )
    parser.add_argument("--name", default="zzai", help="MCP server alias (default: zzai)")
    parser.add_argument(
        "--url",
        default=DEFAULT_MCP_URL,
        help=f"MCP Streamable HTTP endpoint (default: {DEFAULT_MCP_URL}; mirror: {MIRROR_MCP_URL})",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="ZhenZhen AI Agent Token from https://www.zzai.app/console/agent-connect (or set ZZAI_AGENT_TOKEN env var)",
    )
    parser.add_argument(
        "--prompt-token",
        action="store_true",
        help="Prompt interactively for Agent Token without echoing it into shell history",
    )
    parser.add_argument(
        "--clear-token",
        action="store_true",
        help="Remove any stored static Authorization header (switch back to OAuth)",
    )
    parser.add_argument(
        "--legacy-server-url",
        action="store_true",
        help="For antigravity: write legacy `serverUrl` key instead of canonical `url`",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="For claude-code / codex / gemini-cli: execute CLI command instead of only printing it",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run a zero-cost HTTP MCP `initialize` connectivity check against --url",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only run the connectivity check without modifying any config file",
    )
    args = parser.parse_args()

    token = (args.token or os.environ.get("ZZAI_AGENT_TOKEN") or "").strip() or None
    if args.prompt_token and not token:
        entered = getpass.getpass("Enter ZhenZhen AI Agent Token (leave blank for OAuth): ").strip()
        token = entered or None

    if args.verify_only:
        ok = verify_mcp_endpoint(args.url, token)
        raise SystemExit(0 if ok else 1)

    home = Path.home()

    if args.client == "antigravity":
        url_key = "serverUrl" if args.legacy_server_url else "url"
        install_json_config(
            home / ".gemini" / "config" / "mcp_config.json",
            args.name,
            url_key,
            args.url,
            token,
            clear_token=args.clear_token,
        )
    elif args.client == "cursor":
        install_json_config(
            home / ".cursor" / "mcp.json",
            args.name,
            "url",
            args.url,
            token,
            clear_token=args.clear_token,
        )
    elif args.client == "claude-code":
        cmd = ["claude", "mcp", "add", "--scope", "user", "--transport", "http", args.name, args.url]
        if token:
            cmd += ["--header", f"Authorization: Bearer {token}"]
        if args.execute:
            run_cli_command(cmd, "Claude Code")
            print("[INSTALLED] Claude Code MCP server added.")
        else:
            redacted = ["Authorization: Bearer YOUR_ZZAI_AGENT_TOKEN" if x.startswith("Authorization: Bearer ") else x for x in cmd]
            print("Run this command in your terminal (or pass `--execute`):")
            print("  " + format_cmd(redacted))
    elif args.client == "codex":
        cmd = ["codex", "mcp", "add", args.name, "--url", args.url, "--bearer-token-env-var", "ZZAI_AGENT_TOKEN"]
        if args.execute:
            run_cli_command(cmd, "Codex")
            print("[INSTALLED] Codex MCP server added (reads ZZAI_AGENT_TOKEN env var).")
        else:
            print("Set ZZAI_AGENT_TOKEN in your environment, then run (or pass `--execute`):")
            print("  " + format_cmd(cmd))
    elif args.client == "gemini-cli":
        cmd = ["gemini", "mcp", "add", "--scope", "user", "--transport", "http"]
        if token:
            cmd += ["--header", f"Authorization: Bearer {token}"]
        cmd += [args.name, args.url]
        if args.execute:
            run_cli_command(cmd, "Gemini CLI")
            print("[INSTALLED] Gemini CLI MCP server added.")
        else:
            redacted = ["Authorization: Bearer YOUR_ZZAI_AGENT_TOKEN" if x.startswith("Authorization: Bearer ") else x for x in cmd]
            print("Run this command in your terminal (or pass `--execute`):")
            print("  " + format_cmd(redacted))
    elif args.client == "stdio-json":
        snippet = {
            "mcpServers": {
                args.name: {
                    "command": "npx",
                    "args": ["-y", "mcp-remote@latest", args.url, "--header", "Authorization:${AUTH_HEADER}"],
                    "env": {"AUTH_HEADER": "Bearer YOUR_ZZAI_AGENT_TOKEN"},
                }
            }
        }
        print(json.dumps(snippet, ensure_ascii=False, indent=2))

    if args.verify:
        ok = verify_mcp_endpoint(args.url, token)
        if not ok:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
