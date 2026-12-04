# 真真 AI（ZhenZhen AI / ZZAI）官方 MCP 接入与使用指南

> By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

- **真真 AI Agent 接入控制台**：`https://www.zzai.app/console/agent-connect`
- **官方接入指南文档**：`https://www.zzai.app/docs/guide-agent-assistants.html`
- **MCP Streamable HTTP 端点**：
  - 主端点：`https://www.zzai.app/mcp`
  - 官方备用镜像端点：`https://api.seedance.nz/mcp`（若主端点超时，可在脚本中加 `--url https://api.seedance.nz/mcp`）
- **认证方式**：
  1. **Agent Token（Bearer Header）**：在 `https://www.zzai.app/console/agent-connect` 创建专用 Agent Token（只显示一次），以 `Authorization: Bearer <YOUR_ZZAI_AGENT_TOKEN>` 传入。
     - ⚠️ **重要区分**：MCP 使用的 **Agent Token** 与普通 `/v1/responses` 接口使用的 **`sk-...` REST API Key** 为两套独立凭据，**不可混用**。
  2. **OAuth 2.0 + PKCE**：支持直接配置 MCP URL（不写静态 `headers`）后，在支持 OAuth 的客户端中网页登录授权，无需手工复制 Token。

---

## 一、各主流 AI 客户端一键安装与配置

> **安全红线**：以下配置中的 `YOUR_ZZAI_AGENT_TOKEN` 均为占位符；请仅写入本机用户配置目录（推荐通过环境变量 `ZZAI_AGENT_TOKEN` 或 `--prompt-token` 输入以避免留在命令行历史中），**严禁将真实 Token 提交到任何 Git 仓库**！

可直接运行本 Skill 内置的安全安装与校验脚本（`<SKILL_DIR>/scripts/install_zzai_mcp.py`）：
```bash
# 安装到 Google Antigravity 并做零扣费连通性验证（不传 --token 时启用 OAuth）
python scripts/install_zzai_mcp.py --client antigravity --token "YOUR_ZZAI_AGENT_TOKEN" --verify

# 交互式隐藏输入 Token（不留在 Shell 历史记录）
python scripts/install_zzai_mcp.py --client antigravity --prompt-token --verify

# 安装到 Cursor / Claude Code / Codex / Gemini CLI / 通用 stdio 桥接
python scripts/install_zzai_mcp.py --client cursor --token "YOUR_ZZAI_AGENT_TOKEN" --verify
python scripts/install_zzai_mcp.py --client claude-code --token "YOUR_ZZAI_AGENT_TOKEN" --execute --verify
python scripts/install_zzai_mcp.py --client codex --execute --verify
python scripts/install_zzai_mcp.py --client gemini-cli --token "YOUR_ZZAI_AGENT_TOKEN" --execute --verify
python scripts/install_zzai_mcp.py --client stdio-json
```

### 1. Google Antigravity（`~/.gemini/config/mcp_config.json`）
```json
{
  "mcpServers": {
    "zzai": {
      "url": "https://www.zzai.app/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_ZZAI_AGENT_TOKEN"
      }
    }
  }
}
```
*(说明：Antigravity 官方规范优先使用 `"url"`，旧键 `"serverUrl"` 亦向后兼容，需要时可传 `--legacy-server-url`。写入后在 Antigravity `...` → `MCP Servers` 中刷新即可；若不写 `headers` 可直接走 OAuth 授权。)*

### 2. Claude Code
```bash
claude mcp add --scope user --transport http zzai https://www.zzai.app/mcp --header "Authorization: Bearer YOUR_ZZAI_AGENT_TOKEN"
```

### 3. Cursor（`~/.cursor/mcp.json`）
```json
{
  "mcpServers": {
    "zzai": {
      "url": "https://www.zzai.app/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_ZZAI_AGENT_TOKEN"
      }
    }
  }
}
```

### 4. OpenAI Codex
- **Windows PowerShell**：
  ```powershell
  setx ZZAI_AGENT_TOKEN "YOUR_ZZAI_AGENT_TOKEN"
  $env:ZZAI_AGENT_TOKEN = "YOUR_ZZAI_AGENT_TOKEN"
  codex mcp add zzai --url https://www.zzai.app/mcp --bearer-token-env-var ZZAI_AGENT_TOKEN
  ```
- **macOS / Linux**：
  ```bash
  export ZZAI_AGENT_TOKEN="YOUR_ZZAI_AGENT_TOKEN"
  codex mcp add zzai --url https://www.zzai.app/mcp --bearer-token-env-var ZZAI_AGENT_TOKEN
  ```

### 5. Gemini CLI
```bash
gemini mcp add --scope user --transport http --header "Authorization: Bearer YOUR_ZZAI_AGENT_TOKEN" zzai https://www.zzai.app/mcp
```

### 6. OpenClaw / Claude Desktop / 仅支持 Stdio 的客户端（`mcp-remote` 桥接，需 Node.js 18+）
- 支持 Streamable HTTP 的 OpenClaw 版本可直接复用上方 `"url": "https://www.zzai.app/mcp"` 配置；若运行环境仅支持 Stdio，则通过 `mcp-remote` 桥接：
```json
{
  "mcpServers": {
    "zzai": {
      "command": "npx",
      "args": ["-y", "mcp-remote@latest", "https://www.zzai.app/mcp", "--header", "Authorization:${AUTH_HEADER}"],
      "env": {
        "AUTH_HEADER": "Bearer YOUR_ZZAI_AGENT_TOKEN"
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
10. `create_upload {filename, content_type, size_bytes}` — 申请本地参考素材预签名上传句柄
11. `import_media_url {url, kind}` — 直接导入公网 HTTPS 媒体素材

### B. 无限画布工作流工具（12 个，需 `canvas:read / canvas:write / canvas:run` 权限）
`get_canvas_guide`、`list_canvases`、`list_canvas_models`、`get_canvas_outline`、`get_canvas_nodes`、`create_canvas`、`apply_canvas_changes`、`list_canvas_changes`、`undo_canvas_changes`、`quote_canvas_run`、`start_canvas_run`、`get_canvas_run`。

---

## 三、推荐调用流程（Agent 最佳实践）

1. 先调用 `get_account` 确认连通性与单次预算上限。
2. 用 `list_models` + `get_model_schema` 确认目标模型名与必填参数（避免瞎猜参数名）。
3. 如有本地参考素材，采用两步上传：先调用 `create_upload` 获取上传 URL 与素材句柄 → 将本地文件字节上传至该 URL → 再把返回的素材句柄传入 `inputs`。
4. 调用 `estimate_cost` 给用户预估费用。
5. 调用 `generate_image` / `generate_video` / `generate_audio`（务必带 `max_cost` 与 `idempotency_key` 防重复扣费；如返回 `confirmation_required`，先向用户确认费用，再带 `confirm_token` 重新提交）。
6. 用 `get_task(task_id, wait_seconds=30)` 轮询直至完成（若视频耗时超过 50 秒，按循环继续调用 `get_task` 直至返回完成或失败），下载结果后执行 `<SKILL_DIR>/scripts/qc_contact_sheet.py` 自动质检。

---

## 四、常见问题排查（Troubleshooting）

| 问题现象 | 常见原因 | 解决方案 |
| :--- | :--- | :--- |
| **`401 Unauthorized`** | 误填了普通 `/v1/responses` 的 `sk-...` REST API Key、Token 已吊销，或缺少 `Bearer ` 前缀 | 到 `https://www.zzai.app/console/agent-connect` 创建专属 **Agent Token**，运行 `install_zzai_mcp.py --verify-only --token "..."` 自检 |
| **`403 Forbidden`（调用画布工具时）** | Agent Token 未勾选画布作用域 | 在控制台重新签发并勾选 `canvas:read` / `canvas:write` / `canvas:run` 权限 |
| **返回 `confirmation_required`** | 预估费用超过单次免确认阈值或 `max_cost` 保护触发 | 向用户明示费用，获批后携带返回的 `confirm_token` 再次提交 |
| **`create_upload` 后生成报素材不存在** | 只调用了 `create_upload` 获取句柄，未把实际二进制文件 PUT/POST 上传 | 必须先上传文件字节到返回的预签名上传地址，再将句柄传入 `inputs` |
| **视频生成超过 50 秒未返回** | `get_task` 单次 `wait_seconds` 上限为 50 秒 | 正常现象，保持原 `task_id` 循环调用 `get_task` 直至终态，切勿重复提交 `generate_video` |
| **`www.zzai.app/mcp` 网络超时** | 局部 DNS / 线路波动 | 改用官方备用镜像：`python scripts/install_zzai_mcp.py --client <client> --url https://api.seedance.nz/mcp --verify` |
