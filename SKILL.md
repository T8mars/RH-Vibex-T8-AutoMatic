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
  and Infinite Canvas workflows. On first use, ALWAYS ask the user whether to use VibeX
  or 真真AI, and when 真真AI is selected prompt for their Agent Token / API Key and
  install/verify the MCP server via `scripts/install_zzai_mcp.py`.
---

By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

# VibeX & 真真 AI（MCP）双引擎全功能自动化生产 Skill

本 Skill 集成两套经过实战验证的 AI 视频 / 生图 / 音频自动化创作引擎：**① RunningHub VibeX（T8star 辉光版 V5.1 浏览器自动化）** 与 **② 真真 AI（ZZAI 官方 MCP 直连）**，适用于 Antigravity、Claude Code、Codex、Cursor、OpenClaw 等 AI Agent。

---

## 零、首次使用必问：引擎选择与接入路由（MANDATORY FIRST STEP）

> **强制规则**：在每次新任务或新会话**首次调用本 Skill** 时（若用户尚未明确指定引擎），Agent **必须先询问用户**选择以下哪套引擎，**不可擅自默认扣费**：
>
> 1. **VibeX（T8star 辉光版）**：通过浏览器自动化操作 `https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099`，直接消耗 VibeX 网页账号积分/权益，**无需 API Key**；支持 12 款视频模型、17 款生图/图层分解模型、4 大独立音频模式与资产库零弹窗复用。
> 2. **真真 AI（ZZAI MCP）**：通过官方 Streamable HTTP MCP（`https://www.zzai.app/mcp`，控制台 `https://www.zzai.app/console/agent-connect`）直连 23 个 MCP 工具与 400+ 模型（生图/视频/音频/3D/无限画布），支持 `estimate_cost` 生成前估价与预算上限保护。

### 路由分支执行规范
- **若用户选择 `VibeX`**：直接执行下方「第一至第四章」的 VibeX V5.1 全功能自动化流程。
- **若用户选择 `真真 AI`（ZZAI MCP）**：
  1. 先检查当前会话是否已加载真真 AI MCP 工具（如 `get_account` / `list_models` / `generate_image` / `generate_video` / `generate_audio`）。
  2. **若尚未安装或未配置鉴权**：
     - 立即请用户提供其 **真真 AI 的 API Key / Agent Token**（引导其打开 `https://www.zzai.app/console/agent-connect` 创建并复制 Agent Token；同时提醒该 Token 仅保存在本机 MCP 配置中，绝不写入 Git 仓库）。
     - 拿到 Token 后，运行内置安全安装脚本写入本机配置（支持 Antigravity / Cursor / Claude Code / Codex）：
       ```bash
       python scripts/install_zzai_mcp.py --client antigravity --token "<用户提供的ZZAI_TOKEN>"
       ```
     - 若客户端需要重载 MCP 配置，提示用户刷新 MCP 面板后即可调用。
  3. 连通后按 [references/zzai-mcp-guide.md](./references/zzai-mcp-guide.md) 执行标准流程：`get_account` → `list_models` / `get_model_schema` → `create_upload`（如有本地参考素材）→ `estimate_cost` → `generate_*` → `get_task` 轮询下载 → `scripts/qc_contact_sheet.py` 质检。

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

## 二、VibeX 七大黄金操作铁律（实战避坑核心）

### 铁律 1：先一次性批量上传到 `资产库`，后续全程零弹窗 `从资产库选`
- **绝对不要**在每条生成任务里逐个上传本地文件（会反复弹出上传确认，且沙盒临时目录在子代理退出后会被清空）。
- 先整理并核验好本批全部参考图/视频/音频，进入 **`资产库`（`/assets`）** 一次多选批量上传（用户仅点一次确认），后续全部点击 **`从资产库选`** 实现 100% 零弹窗。

### 铁律 2：严清旧槽位 + 逐张按顺序绑定 `@图片1` / `@图片2` / `@图片3` / `@音频1`
- 每条新任务前先清空残留槽位，多图参考时通过 `从资产库选` **逐张按顺序**选入并核对槽位标签与提示词里的 `@图片1/2/3/@音频1` 一致；不克隆人声时确保 `@音频1` 为空。

### 铁律 3：处理 `宽审核` 5 秒弹窗 & 切勿误点 `AI 优化提示词`
- 首次点 `宽审核`（或 `Seedream 5.5 宽审`）会弹出 **5 秒倒计时 `用户须知及免责申明`**，需等 5 秒结束 → 勾选同意 → 点击 `同意`。
- 提示词旁的 **`AI 优化提示词`** 按 Token 额外扣费，Agent 已写好提示词时**严禁误点**。

### 铁律 4：按「波次（Wave）」3–5 条并发提交 + 每波新建独立浏览器子代理
- 长视频（15–23s）建议 **3–4 条/波**；短视频（5–10s）/生图/音频建议 **5 条/波**。
- 每波新启一个干净浏览器子代理并从外部 JSON/TXT 读取提示词，避免单子代理步数超限截断。

### 铁律 5：提取 `rhTaskId` + 直链 `output_url` 用 Python 并发下载
- 绕过浏览器点击 `下载` 变新标签页内联播放的陷阱：子代理等全部 `已完成` 后回传 `rhTaskId` + `output_url`，由宿主机运行 [scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py) 并发下载。

### 铁律 6：可选精确积分查询 & Topaz 1080P 超分（必须 `plus` 48G）
- 纯下载无需 API Key；如需精确 `chargedPoint`（`--query-points`）或 Topaz 1080P 超分（`--upscale-1080p`，必须 `instanceType="plus"` 48G），仅通过环境变量 `RUNNINGHUB_API_KEY` 或本地未入库 `--config` 读取，**严禁提交个人 API Key**。

### 铁律 7：自动 `ffprobe` + 抽帧接触表质检
- 每波完成后运行 [scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py) 批量体检音画流并拼出核验长图；关键中文口播先抽 MP3 听检发音再超分。

---

## 三、双引擎执行决策流

```mermaid
flowchart TD
    S["首次启动本 Skill"] --> Q{"询问用户选择哪套引擎?"}
    Q -- "1. VibeX (浏览器自动化·走积分)" --> V1["素材一次批量进资产库"]
    V1 --> V2["按 3-5 条/波并发生成<br/>视频12 / 生图17 / 音频4"]
    V2 --> V3["vibex_wave_postprocess.py<br/>直链下载 + 可选查积分/1080P"]
    V3 --> QC["qc_contact_sheet.py 自动质检交付"]

    Q -- "2. 真真AI (ZZAI MCP·API直连)" --> Z1{"本机已安装并鉴权<br/>zzai MCP?"}
    Z1 -- 否 --> Z2["请用户提供真真AI API Key/Agent Token<br/>(https://www.zzai.app/console/agent-connect)"]
    Z2 --> Z3["运行 install_zzai_mcp.py 安装配置"]
    Z3 --> Z4["MCP: list_models → estimate_cost<br/>→ generate_* → get_task"]
    Z1 -- 是 --> Z4
    Z4 --> QC
```

---

## 四、内置脚本与完整参考文档

- **真真 AI（ZZAI）官方 MCP 接入与 23 工具手册**：[references/zzai-mcp-guide.md](./references/zzai-mcp-guide.md)
- **真真 AI MCP 一键安全安装脚本（支持 Antigravity / Cursor / Claude Code / Codex）**：[scripts/install_zzai_mcp.py](./scripts/install_zzai_mcp.py)
- **VibeX V5.1 全功能与模型参数目录（12 视频 + 17 生图 + 4 音频 + 分镜/广场/MCP）**：[references/full-platform-catalog.md](./references/full-platform-catalog.md)
- **浏览器子代理标准模板库（资产库 / 视频 / 生图 / 音频）**：[references/subagent-templates.md](./references/subagent-templates.md)
- **Wan 3.0 / Seedance 2.5 提示词避坑手册**：[references/prompt-engineering-playbook.md](./references/prompt-engineering-playbook.md)
- **波次并发下载 + 查积分 + Topaz 1080P 超分脚本**：[scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py)
- **批量 `ffprobe` 体检 + 抽帧长图质检脚本**：[scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py)
- **本地配置模板（零真实密钥）**：[config.example.json](./config.example.json)
