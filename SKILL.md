---
name: vibex-t8star-automation
description: >-
  By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099。
  Dual-engine production Agent Skill for AI video, image, and audio batch generation:
  (1) RunningHub VibeX (T8star 辉光版 V5.1) browser automation + Python post-processing
  across 12 Video models, 17 Image models, 4 Audio Workbench modes, Storyboard, Asset
  Library single-batch pre-upload, and 3-5 clip concurrent waves (zero API key needed);
  (2) ZhenZhen AI (真真AI / ZZAI) official MCP (`https://www.zzai.app/mcp`, console
  `https://www.zzai.app/console/agent-connect`) with 23 MCP tools across 400+ models
  and Infinite Canvas workflows. Use when the user asks for 批量生视频、批量生图、
  透明底生图、图层分解、AI配音、视频翻配、音频分轨、剧本分镜、VibeX、RunningHub、
  真真AI、ZZAI、Wan 3.0、Seedance, or automated multimodal media batches. On first use,
  ALWAYS ask the user whether to use VibeX or 真真AI, and when 真真AI is selected prompt
  for their Agent Token (or OAuth) and install/verify the MCP server via
  `scripts/install_zzai_mcp.py`.
---

By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

# VibeX & 真真 AI（MCP）双引擎全功能自动化生产 Skill

本 Skill 集成两套经过实战验证的 AI 视频 / 生图 / 音频自动化创作引擎：**① RunningHub VibeX（T8star 辉光版 V5.1 浏览器自动化）** 与 **② 真真 AI（ZZAI 官方 MCP 直连）**，适用于 Antigravity、Claude Code、Codex、Cursor、Gemini CLI、OpenClaw 等 AI Agent。

> **路径说明**：本文及参考文档中的 `scripts/...` 均指本 Skill 根目录下的相对路径（`<SKILL_DIR>/scripts/...`，例如 `~/.agents/skills/vibex-t8star-automation/scripts/...`）。在用户业务项目目录执行命令时，请自动解析为本 Skill 的实际绝对路径。

---

## 零、首次使用必问：引擎选择与接入路由（MANDATORY FIRST STEP）

> **强制规则（首次提问 + 会话记忆）**：
> - 在每次新会话**首次调用本 Skill** 时（若用户首条消息尚未明确指定引擎），Agent **必须先询问用户**选择以下哪套引擎，**不可擅自默认扣费**：
>   1. **VibeX（T8star 辉光版）**：通过浏览器自动化操作 `https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099`，直接消耗 VibeX 网页账号积分/权益，**无需 API Key**；支持 12 款视频模型、17 款生图/图层分解模型、4 大独立音频模式与资产库零弹窗复用。
>   2. **真真 AI（ZZAI MCP）**：通过官方 Streamable HTTP MCP（`https://www.zzai.app/mcp`，镜像 `https://api.seedance.nz/mcp`，控制台 `https://www.zzai.app/console/agent-connect`）直连 23 个 MCP 工具与 400+ 模型（生图/视频/音频/3D/无限画布），支持 `estimate_cost` 生成前估价与预算上限保护。
> - **会话内免打扰**：用户在本会话已选定引擎（或在首条消息中已明确指定 VibeX / 真真 AI）后，后续轮次/波次沿用已选引擎，**不再重复询问**；仅在用户主动切换或开启新会话时重新确认。

### 路由分支执行规范
- **若用户选择 `VibeX`**：
  - 先检查当前 Agent 环境是否具备浏览器操控能力（如 `browser` subagent / Playwright / Browser MCP）。
  - 若当前为无浏览器工具的纯 CLI 环境（如未配浏览器 MCP 的 Claude Code / Codex），立即告知用户并提供两个替代方案：① 挂载浏览器 MCP 或前往 VibeX 内置 `外部助手`（`/agent-access`）接入 VibeX MCP；② 直接切换至 **真真 AI（ZZAI MCP）** 引擎。
  - 若具备浏览器能力，直接执行下方「第一至第四章」的 VibeX V5.1 全功能自动化流程。
- **若用户选择 `真真 AI`（ZZAI MCP）**：
  1. 先检查当前会话是否已加载真真 AI MCP 工具（如 `get_account` / `list_models` / `generate_image` / `generate_video` / `generate_audio`）。
  2. **若尚未安装或未配置鉴权**：
     - 立即询问并引导用户二选一完成鉴权：
       - **方式 A（推荐 · Agent Token）**：请用户打开 `https://www.zzai.app/console/agent-connect` 创建并复制 **Agent Token**（⚠️ 明确提醒：MCP 使用的是专属 **Agent Token**，**不是**普通 `/v1/responses` 的 `sk-...` REST API Key，两者不可混用）。
       - **方式 B（OAuth 2.0 网页登录）**：在支持 OAuth 的客户端（如 Antigravity / Cursor / Claude Code）中不传 `--token` 写入 MCP URL 后，在客户端 MCP 面板完成网页授权。
     - **凭证安全红线**：收到用户提供的 Token 后，**仅写入本机 MCP 配置文件**（优先走 `ZZAI_AGENT_TOKEN` 环境变量或 `--prompt-token`），**严禁在对话回复或日志中回显明文 Token，严禁写入项目目录或任何 Git 仓库**。
     - 按当前客户端类型运行内置安全安装与连通性验证脚本（`--client` 可选 `antigravity | cursor | claude-code | codex | gemini-cli | stdio-json`；CLI 客户端需加 `--execute` 才会实际执行）：
       ```bash
       # Antigravity / Cursor（自动写入本机配置并做零扣费连通性校验）
       python "<SKILL_DIR>/scripts/install_zzai_mcp.py" --client antigravity --token "<用户提供的AGENT_TOKEN>" --verify

       # Claude Code / Codex / Gemini CLI（加 --execute 实际执行注册）
       python "<SKILL_DIR>/scripts/install_zzai_mcp.py" --client claude-code --token "<用户提供的AGENT_TOKEN>" --execute --verify
       ```
     - 若客户端需要重载 MCP 配置，提示用户刷新 MCP 面板（Antigravity：`...` → `MCP Servers`）后即可调用。
  3. 连通后按 [references/zzai-mcp-guide.md](./references/zzai-mcp-guide.md) 执行标准流程：`get_account` → `list_models` / `get_model_schema` → `create_upload`（如有本地参考素材）→ `estimate_cost` → `generate_*`（带 `max_cost` 与 `idempotency_key`）→ `get_task` 轮询下载 → `scripts/qc_contact_sheet.py` 质检。

---

## 一、VibeX 引擎入口与全功能速查（完整参数表见 [full-platform-catalog.md](./references/full-platform-catalog.md)）

- **VibeX 应用入口（T8star 辉光版 V5.1）**：`https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099`
- **五大核心工作区标签页**：
  1. **视频生成**（`参考生视频` / `文字生视频` / `图片生视频` / `视频续生` / `草稿增强`）：
     - **12 款视频模型**：`Wan 3.0` / `Wan 3.0 高速`（主力推荐：`720P` + `宽审核` + `2–30s` + 10 图/5 视/5 音）、`SD2.5标准版`（最多 30 图 + 10 视 + 10 音，`480p–4K`）、`SD2.5 Fast`、`SD2.0标准版/Fast/Mini`（含 `原生 1080p`/`原生 4K`）、`Magi 2`（原生 `1080p` 含音效）、`Kling 4.0`（无水印）、`Vidu Q4`（12 图，`540p–4K`）、`Flux3 Video`（独有 `视频续生` / `草稿增强` 与 `审核容忍度 0–4`）、`MiniMax H3`（`2K`）。
  2. **图像生成与编辑**（`图像编辑` 标签页 · 0 图=文生图，1–N 图=图生图/融合/编辑）：
     - **17 款图像模型**：`GPT-2.6 Sunburst/Flare` & `GPT-2.5`（支持**透明背景 PNG/SVG** 与自定义尺寸）、`Seedream 5.5`（支持**`图层分解` 2–100 层 + OCR 识别文字层**）、`Qwen-Image-3 / Pro`（**强中文文字 + 单次 1–6 张批量出图**）、`Nano-Banana-Pro / 2 / 2.1`（14 图参考/超宽画幅）、`MAI 2.7 / Flash`（16 图参考）、`GPT-Image-2`、`Seedream V5 Pro`、`香蕉Lite`。
  3. **独立音频工作台**（`音频生成` 标签页 → `音频工作台`，支持 `国内 Doubao` / `海外宽审 Dola` 双线路，`0 / 5` 并发）：
     - **4 大音频子模式**：① `音频生成`（人声/音效/音乐最长 6 分钟，支持 6 段参考音或 1 张参考图）；② `视频配音`；③ `视频翻配`（**30 国语言一键翻译配音** + 对白增强 + 可选 `.srt` 字幕）；④ `音频分轨`（拆人声/BGM/音效最多 6 轨）。
  4. **剧本分镜 & 趣味剧本**（`剧本分镜`、`世界杯剧本`）：对话式分镜导演 + 一键送视频生成。
  5. **资产库 / 作品广场 / 任务日志 / 外部助手**：
     - `资产库`（`/assets`）：图像/视频/音频/收藏统一管理与搜索。
     - `作品广场`（`/plaza`）：卡片点开支持 **`一键复制同款，去首页生成`**。
     - `任务日志`（`/task-logs`）：⚠️ **仅支持点击顶部导航栏 SPA 进入，直接地址栏输入 `/task-logs` 会报 HTTP 500**。
     - `外部助手`（`/agent-access`）：内置 VibeX MCP 接入中心。

---

## 二、VibeX 七大黄金操作铁律与异常恢复（实战避坑核心）

### 铁律 1：先一次性批量上传到 `资产库`，后续全程零弹窗 `从资产库选`
- **绝对不要**在每条生成任务里逐个上传本地文件（会反复弹出上传确认，且沙盒临时目录在子代理退出后会被清空）。
- 先整理并核验好本批全部参考图/视频/音频，进入 **`资产库`（`/assets`）** 一次多选批量上传（用户仅点一次确认；若含多种媒体类型，建议按图像/视频/音频分组各一次多选上传），后续全部点击 **`从资产库选`** 实现 100% 零弹窗。

### 铁律 2：严清旧槽位 + 逐张按顺序绑定 `@图片1` / `@图片2` / `@图片3` / `@音频1`
- 每条新任务前先清空残留槽位，多图参考时通过 `从资产库选` **逐张按顺序**选入并核对槽位标签与提示词里的 `@图片1/2/3/@音频1` 一致；不克隆人声时确保 `@音频1` 为空。

### 铁律 3：处理 `宽审核` 5 秒弹窗 & 切勿误点 `AI 优化提示词`
- 首次点 `宽审核`（或 `Seedream 5.5 宽审`）会弹出 **5 秒倒计时 `用户须知及免责申明`**，需等 5 秒结束 → 勾选同意 → 点击 `同意`。
- 提示词旁的 **`AI 优化提示词`** 按 Token 额外扣费，Agent 已写好提示词时**严禁误点**。

### 铁律 4：按「波次（Wave）」3–5 条并发提交 + 每波新建独立浏览器子代理
- 长视频（15–23s）建议 **3–4 条/波**；短视频（5–10s）/生图/音频建议 **5 条/波**。
- 每波新启一个干净浏览器子代理并从外部 JSON/TXT 读取提示词，避免单子代理步数超限截断。

### 铁律 5：提取 `rhTaskId` + 直链 `output_url` 用 Python 并发下载
- 绕过浏览器点击 `下载` 变新标签页内联播放的陷阱：子代理等全部 `已完成` 后回传 `rhTaskId` + `output_url`，由宿主机运行 [scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py) 并发下载（支持视频、图像、音频及单任务多输出，单项失败不丢整波报告；JSON 格式见 [subagent-templates.md](./references/subagent-templates.md) 模板 6）。

### 铁律 6：可选精确积分查询 & Topaz 1080P 超分（必须 `plus` 48G）
- 纯下载无需 API Key；如需精确 `chargedPoint`（`--query-points`）或 Topaz 1080P 超分（`--upscale-1080p`，必须 `instanceType="plus"` 48G，仅作用于视频文件），仅通过环境变量 `RUNNINGHUB_API_KEY` 或本地未入库 `--config` 读取，**严禁提交个人 API Key**。

### 铁律 7：自动 `ffprobe` / 图像体检 + 抽帧接触表质检
- 每波完成后运行 [scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py) 批量体检视频（自动适配 2s 短视频不越界、标记 `[NO AUDIO]`）与图像并拼出核验长图；关键中文口播先抽 MP3 听检发音再超分。

### 异常恢复 SOP（登录过期 / 审核拦截 / 子代理超时）
- **登录/扫码弹窗**：若页面跳转登录或二维码，子代理必须立即暂停并请用户亲自在浏览器中完成登录，**严禁向用户索要密码或验证码**，登录后再继续。
- **审核失败（NSFW/风控）**：从顶部导航栏点击进入 `任务日志`（切勿直接输入 `/task-logs`）读取失败原因 → 核对是否开启 `宽审核` / `Flux3 审核容忍度` / `海外宽审 Dola` → 按 [prompt-engineering-playbook.md](./references/prompt-engineering-playbook.md) 去除 IP 名称或敏感词 → **仅重提失败条目**。
- **子代理超时中断**：切勿盲目整波重提！先派新子代理检查 `我的作品库` / `任务日志` 中已提交任务的 `rhTaskId` 与状态，已进入队列的直接等待收割，仅补提交未提交条目，防止重复扣费。

---

## 三、双引擎执行决策流

```mermaid
flowchart TD
    S["新会话首次启动本 Skill"] --> Q{"询问用户选择哪套引擎?<br/>(选定后本会话沿用不再重复问)"}
    Q -- "1. VibeX (浏览器自动化·走积分)" --> V0{"当前 Agent 具备<br/>浏览器操控能力?"}
    V0 -- 否 --> VAlt["提示挂载浏览器 MCP / VibeX 外部助手<br/>或切换真真 AI MCP"]
    V0 -- 是 --> V1["素材一次批量进资产库"]
    V1 --> V2["按 3-5 条/波并发生成<br/>视频12 / 生图17 / 音频4 / 分镜"]
    V2 --> V3["vibex_wave_postprocess.py<br/>直链下载 + 可选查积分/1080P"]
    V3 --> QC["qc_contact_sheet.py 自动质检交付"]

    Q -- "2. 真真AI (ZZAI MCP·API直连)" --> Z1{"本机已安装并鉴权<br/>zzai MCP?"}
    Z1 -- 否 --> Z2["请用户提供 Agent Token (≠ sk- Key)<br/>或走 OAuth (zzai.app/console/agent-connect)"]
    Z2 --> Z3["运行 install_zzai_mcp.py 安装并 --verify"]
    Z3 --> Z4["MCP: get_account → list_models →<br/>estimate_cost → generate_* → get_task"]
    Z1 -- 是 --> Z4
    Z4 --> QC
```

---

## 四、内置脚本与完整参考文档

- **真真 AI（ZZAI）官方 MCP 接入、23 工具手册与排错指南**：[references/zzai-mcp-guide.md](./references/zzai-mcp-guide.md)
- **Seedance / 真真 AI · Suno v6（`suno-generation`）定制音乐生成 API 指南**：[references/seedance-suno-v6-guide.md](./references/seedance-suno-v6-guide.md)
- **Suno v6 一键音乐生成 + BPM/Drop 节拍分析脚本（`api.seedance.nz/v1/music/generations`）**：[scripts/suno_v6_generate.py](./scripts/suno_v6_generate.py)
- **真真 AI MCP 一键安全安装与连通性校验脚本（支持 6 大客户端）**：[scripts/install_zzai_mcp.py](./scripts/install_zzai_mcp.py)
- **VibeX V5.1 全功能与模型参数目录（12 视频 + 17 生图 + 4 音频 + 分镜/广场/MCP）**：[references/full-platform-catalog.md](./references/full-platform-catalog.md)
- **浏览器子代理标准模板库（输入/输出 JSON 契约 + 资产库/视频/生图/音频/分镜 + 异常恢复）**：[references/subagent-templates.md](./references/subagent-templates.md)
- **多模态提示词实战避坑手册（中英视频口播 / 生图 / 音频工作台）**：[references/prompt-engineering-playbook.md](./references/prompt-engineering-playbook.md)
- **波次并发下载 + 查积分 + Topaz 1080P 超分脚本**：[scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py)
- **批量视频/图像体检 + 抽帧长图质检脚本**：[scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py)
- **本地配置模板（零真实密钥）**：[config.example.json](./config.example.json)
