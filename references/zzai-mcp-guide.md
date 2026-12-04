# 真真 AI（ZhenZhen AI / ZZAI）官方 MCP 接入与使用指南

> By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

- **真真 AI Agent 接入控制台**：`https://www.zzai.app/console/agent-connect`
- **官方接入指南文档**：`https://www.zzai.app/docs/guide-agent-assistants.html`
- **MCP Streamable HTTP 端点**：
  - `www.zzai.app` 实测有效端点：`https://www.zzai.app/mcp`
  - 主站镜像端点：`https://api.seedance.nz/mcp`
- **认证方式**：
  1. **Agent Token（Bearer Header）**：在 `https://www.zzai.app/console/agent-connect` 创建专用 Agent Token（只显示一次），以 `Authorization: Bearer <YOUR_ZZAI_API_KEY>` 传入。
     - ⚠️ **重要区分**：MCP 使用的 **Agent Token** 与普通 `/v1/responses` 接口使用的 **API Key** 为两套独立凭据，**不可混用**。
  2. **OAuth 2.0 + PKCE**：支持直接配置 MCP URL 后在支持 OAuth 的客户端里扫码/登录授权，无需手工复制 Token。

---

## 一、各主流 AI 客户端一键安装与配置

> **安全红线**：以下配置中的 `YOUR_ZZAI_API_KEY` 均为占位符；请仅写入本机配置目录，**严禁将真实 Token/API Key 提交到任何 Git 仓库**！

也可以直接运行本 Skill 内置的安全安装脚本：
```bash
# 安装到 Google Antigravity（不传 --token 时启用 OAuth / 稍后补填）
python scripts/install_zzai_mcp.py --client antigravity --token "YOUR_ZZAI_API_KEY"

# 安装到 Cursor / Claude Code / Codex / 通用 stdio 桥接
python scripts/install_zzai_mcp.py --client cursor --token "YOUR_ZZAI_API_KEY"
python scripts/install_zzai_mcp.py --client claude-code --token "YOUR_ZZAI_API_KEY"
python scripts/install_zzai_mcp.py --client codex --token "YOUR_ZZAI_API_KEY"
```

### 1. Google Antigravity（`~/.gemini/config/mcp_config.json`）
```json
{
  "mcpServers": {
    "zzai": {
      "serverUrl": "https://www.zzai.app/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_ZZAI_API_KEY"
      }
    }
  }
}
```
*(提示：也可在 Antigravity 面板 `...` → `MCP Servers` → `Manage MCP Servers` → `View raw config` 中查看并刷新；若不写 `headers` 可尝试通过 OAuth 授权连接。)*

### 2. Claude Code
```bash
claude mcp add --scope user --transport http zzai https://www.zzai.app/mcp --header "Authorization: Bearer YOUR_ZZAI_API_KEY"
```

### 3. Cursor（`~/.cursor/mcp.json`）
```json
{
  "mcpServers": {
    "zzai": {
      "url": "https://www.zzai.app/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_ZZAI_API_KEY"
      }
    }
  }
}
```

### 4. OpenAI Codex
- **Windows PowerShell**：
  ```powershell
  setx ZZAI_AGENT_TOKEN "YOUR_ZZAI_API_KEY"
  $env:ZZAI_AGENT_TOKEN = "YOUR_ZZAI_API_KEY"
  codex mcp add zzai --url https://www.zzai.app/mcp --bearer-token-env-var ZZAI_AGENT_TOKEN
  ```
- **macOS / Linux**：
  ```bash
  export ZZAI_AGENT_TOKEN="YOUR_ZZAI_API_KEY"
  codex mcp add zzai --url https://www.zzai.app/mcp --bearer-token-env-var ZZAI_AGENT_TOKEN
  ```

### 5. Gemini CLI
```bash
gemini mcp add --scope user --transport http --header "Authorization: Bearer YOUR_ZZAI_API_KEY" zzai https://www.zzai.app/mcp
```

### 6. 仅支持 Stdio 的客户端（`mcp-remote` 桥接，需 Node.js 18+）
```json
{
  "mcpServers": {
    "zzai": {
      "command": "npx",
      "args": ["-y", "mcp-remote@latest", "https://www.zzai.app/mcp", "--header", "Authorization:${AUTH_HEADER}"],
      "env": {
        "AUTH_HEADER": "Bearer YOUR_ZZAI_API_KEY"
      }
    }
  }
}
```

---

## 二、真真 AI MCP 提供的 23 个核心工具

### A. 账户、模型发现、估价、素材与多模态生成（11 个）
1. `get_account {}` — 查询账户状态与预算额度
2. `list_models {kind, query, limit}` — 检索平台 400+ 模型（视频/图像/音频/3D）
3. `get_model_schema {model}` — 获取指定模型的精确参数 Schema
4. `estimate_cost {model, prompt, params, inputs, count}` — **生成前先估价**（强烈建议大批量前调用）
5. `generate_image {model, prompt, params, inputs, count, max_cost, idempotency_key, confirm_token}` — 图像生成/编辑
6. `generate_video {model, prompt, params, inputs, count, max_cost, idempotency_key, confirm_token}` — 视频生成
7. `generate_audio {model, prompt, params, inputs, count, max_cost, idempotency_key, confirm_token}` — 音频/配音/音乐生成
8. `get_task {task_id, wait_seconds}` — 轮询任务进度与下载结果（单次 `wait_seconds` 上限 50）
9. `list_tasks {limit}` — 查看近期任务列表
10. `create_upload {filename, content_type, size_bytes}` — 上传本地参考图/视频/音频
11. `import_media_url {url, kind}` — 直接导入公网 HTTPS 媒体素材

### B. 无限画布工作流工具（12 个，需 `canvas:read / canvas:write / canvas:run` 权限）
`get_canvas_guide`、`list_canvases`、`list_canvas_models`、`get_canvas_outline`、`get_canvas_nodes`、`create_canvas`、`apply_canvas_changes`、`list_canvas_changes`、`undo_canvas_changes`、`quote_canvas_run`、`start_canvas_run`、`get_canvas_run`。

---

## 三、推荐调用流程（Agent 最佳实践）

1. 先调用 `get_account` 确认连通性与单次预算上限。
2. 用 `list_models` + `get_model_schema` 确认目标模型名与必填参数（避免瞎猜参数名）。
3. 如有本地参考素材，先用 `create_upload` 上传拿到素材引用；再调用 `estimate_cost` 给用户预估费用。
4. 调用 `generate_image` / `generate_video` / `generate_audio`（推荐带 `max_cost` 与 `idempotency_key` 防重复扣费；如返回 `confirmation_required`，向用户确认后再带 `confirm_token` 提交）。
5. 用 `get_task(task_id, wait_seconds=30)` 轮询直至完成并下载结果，再执行 `scripts/qc_contact_sheet.py` 自动质检。
