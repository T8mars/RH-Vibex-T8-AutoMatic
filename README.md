# RH-Vibex-T8-AutoMatic

> **By T8star，B站：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)，vibex应用地址：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](./requirements.txt)
[![VibeX V5.1](https://img.shields.io/badge/VibeX-T8star%20%E8%BE%89%E5%85%89%E7%89%88%20V5.1-ff6b35.svg)](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)
[![ZZAI MCP](https://img.shields.io/badge/ZhenZhen%20AI-MCP%2023%20Tools-6c5ce7.svg)](https://www.zzai.app/console/agent-connect)
[![Bilibili](https://img.shields.io/badge/Bilibili-T8star-00A1D6.svg)](https://space.bilibili.com/385085361)

一套可直接交给 AI Agent（**Antigravity / Claude Code / Codex / Cursor / Gemini CLI / OpenClaw**）调用的 **VibeX（T8star 辉光版 V5.1）& 真真 AI（ZZAI MCP）双引擎全功能自动化生产 Skill 与工具包**。

- **首次使用智能路由**：新会话首次触发本 Skill 时，Agent 会**先询问你本次使用 VibeX 还是真真 AI**（选定后本会话自动沿用不再打扰）；选 VibeX 走零弹窗浏览器批量自动化（免 API Key），选真真 AI 则自动引导配置 **Agent Token / OAuth** 并一键安装验证官方 MCP！

---

## 双引擎对比与选型一览

| 维度 | 引擎 1：RunningHub VibeX（T8star 辉光版 V5.1） | 引擎 2：真真 AI（ZZAI 官方 MCP） |
| :--- | :--- | :--- |
| **接入方式** | 浏览器自动化操控网页（无需 API Key） | Streamable HTTP MCP 直连（`https://www.zzai.app/mcp`） |
| **鉴权与计费** | 消耗 VibeX 网页账号积分 / 75 折权益 | Agent Token（非 `sk-` Key）或 OAuth 2.0，支持 `estimate_cost` 估价 |
| **核心能力** | 12 视频 + 17 生图/图层分解 + 4 独立音频 + 剧本分镜 | 23 个 MCP 工具、400+ 多模态模型 + 12 个无限画布工作流工具 |
| **适用环境** | 带浏览器能力的 Agent（Antigravity / Playwright 等） | 所有支持 MCP 的 Agent（含纯命令行 Claude Code / Codex / OpenClaw） |
| **最佳场景** | 多图参考批量视频波次、图层分解、30 语种视频翻配、免 API 生产 | 纯工具调用、生成前估价与预算上限保护、无限画布编排 |

---

## 双引擎全平台能力明细

### 引擎 1：RunningHub VibeX（T8star 辉光版 V5.1 · 浏览器自动化）
- **视频生成（12 款模型）**：`Wan 3.0 / 高速`、`SD2.5 标准版 / Fast`、`SD2.0 标准版 / Fast / Mini`、`Magi 2`、`Kling 4.0`、`Vidu Q4`、`Flux3 Video`（含 `视频续生` & `草稿增强`）、`MiniMax H3`。
- **图像生成与编辑（17 款模型 · `图像编辑`）**：`GPT-2.6 Sunburst/Flare` & `GPT-2.5`（支持**透明底 PNG/SVG**）、`Seedream 5.5`（支持**`图层分解` 2–100 层 + OCR 文字层识别**）、`Qwen-Image-3 / Pro`（**单次批量 1–6 张 + 强中文文字**）、`Nano-Banana-Pro / 2 / 2.1`、`MAI 2.7 / Flash`、`GPT-Image-2`、`Seedream V5 Pro`、`香蕉Lite`。
- **独立音频工作台（`音频生成` · V5.1 新增）**：支持 `国内 Doubao` / `海外宽审 Dola` 双线路、`0 / 5` 并发，内置 **4 大模式**：`音频生成`（人声/音效/音乐最长 6 分钟）、`视频配音`、`视频翻配`（**30 国语言 + `.srt` 字幕**）、`音频分轨`（拆人声/BGM/音效最多 6 轨）。
- **剧本分镜 & 广场 & 资产库**：对话式 `剧本分镜导演`、资产库一次批量零弹窗上传、`作品广场` 一键复制同款、`/task-logs` SPA 导航避坑。

### 引擎 2：真真 AI（ZhenZhen AI / ZZAI · 官方 MCP 直连 + Suno v6 音乐 API）
- **控制台与文档**：[https://www.zzai.app/console/agent-connect](https://www.zzai.app/console/agent-connect)（MCP 主端点：`https://www.zzai.app/mcp`，备用镜像：`https://api.seedance.nz/mcp`，AI 完整 API 文档：`https://api.seedance.nz/docs/llms.txt`）
- **23 个官方 MCP 工具**：覆盖 400+ 模型检索、生成前 `estimate_cost` 精确估价、生图 / 视频 / 音频生成、本地素材上传与 URL 导入、以及 12 个无限画布工作流工具。
- **Suno v6 定制配乐生成（`suno-generation`）**：支持直调 `POST https://api.seedance.nz/v1/music/generations`（`version: "v6"` / `v6-wild` / `v6-mini`，见 [references/seedance-suno-v6-guide.md](./references/seedance-suno-v6-guide.md) 与 [scripts/suno_v6_generate.py](./scripts/suno_v6_generate.py)），自动轮询下载双轨 MP3 并分析 BPM / Drop / 节拍点。
- **一键本地安装与连通性校验脚本**（⚠️ 注意：传入的是 `/console/agent-connect` 创建的 **Agent Token**，而非普通 `sk-` REST API Key；也可不传 `--token` 走 OAuth 授权，或加 `--prompt-token` 隐式输入防进命令历史）：
  ```bash
  # Google Antigravity（安全原子写入 ~/.gemini/config/mcp_config.json，绝不入库）
  python scripts/install_zzai_mcp.py --client antigravity --token "YOUR_ZZAI_AGENT_TOKEN" --verify

  # Cursor / Claude Code / Codex / Gemini CLI / 通用 stdio 桥接（OpenClaw 等）
  python scripts/install_zzai_mcp.py --client cursor --token "YOUR_ZZAI_AGENT_TOKEN" --verify
  python scripts/install_zzai_mcp.py --client claude-code --token "YOUR_ZZAI_AGENT_TOKEN" --execute --verify
  python scripts/install_zzai_mcp.py --client codex --execute --verify
  python scripts/install_zzai_mcp.py --client gemini-cli --token "YOUR_ZZAI_AGENT_TOKEN" --execute --verify
  python scripts/install_zzai_mcp.py --client stdio-json
  ```

---

## 快速安装 Skill 到你的 Agent

### 方式 1：Git 克隆到对应 Agent 的 Skills 目录

- **Antigravity / Codex / OpenClaw / 通用 `.agents/skills`：**
  ```bash
  git clone https://github.com/T8mars/RH-Vibex-T8-AutoMatic.git ~/.agents/skills/vibex-t8star-automation
  ```
- **Claude Code（`~/.claude/skills`）：**
  ```bash
  git clone https://github.com/T8mars/RH-Vibex-T8-AutoMatic.git ~/.claude/skills/vibex-t8star-automation
  ```
- **Cursor（`~/.cursor/skills` 或项目 `.cursor/skills`）：**
  ```bash
  git clone https://github.com/T8mars/RH-Vibex-T8-AutoMatic.git ~/.cursor/skills/vibex-t8star-automation
  ```
- **项目级 Skill（仅当前工作区生效）：**
  ```bash
  git clone https://github.com/T8mars/RH-Vibex-T8-AutoMatic.git ./.agents/skills/vibex-t8star-automation
  ```

*(Windows PowerShell 可将 `~` 替换为 `$HOME`，例如 `$HOME\.agents\skills\vibex-t8star-automation`。)*

### 方式 2：使用独立分享 ZIP 包
解压 `RH-Vibex-T8-AutoMatic-skill.zip`，将里面的 `vibex-t8star-automation` 文件夹放到上述任意 `skills/` 目录即可自动加载。

### 安装后直接这样对 Agent 说
- *"用 vibex-t8star-automation 帮我把 `./refs/` 里的 10 张人物图批量生成 6 秒鼓掌视频，自动下载并拼出质检图"*
- *"调用 vibex-t8star-automation，我这次想用真真 AI，先帮我安装 MCP，再估价生成 4 张赛博朋克 2K 海报"*
- *"用 VibeX 独立音频工作台的「视频翻配」把 `demo.mp4` 翻配成英文和日文两个版本"*

---

## Python 辅助脚本用法

> **路径提示**：若本 Skill 安装在全局目录（如 `~/.agents/skills/vibex-t8star-automation`），在你的业务项目目录运行脚本时，请将下方 `scripts/...` 替换为 `<SKILL_DIR>/scripts/...`。

### 1. 安装依赖
```bash
pip install -r requirements.txt
```
*(视频质检需要本机已安装 `ffmpeg` / `ffprobe` 并加入 `PATH`：Windows 可执行 `winget install Gyan.FFmpeg`，macOS 可执行 `brew install ffmpeg`。)*

### 2. 安全配置提示（零硬编码密钥）

> **安全提示**：本仓库不含任何真实 API Key / Agent Token；请仅通过环境变量或本机未入库的 `config.json` / `~/.gemini/config/mcp_config.json` 保管凭据，切勿提交到公开仓库！

```bash
# VibeX 并发下载（支持视频/图像/音频，无需 API Key；wave1.json 格式见 references/subagent-templates.md 模板 6）
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs

# VibeX 并发下载 + 精确积分查询 + Topaz 1080P 超分（需 RUNNINGHUB_API_KEY 环境变量或 --config）
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points --upscale-1080p --report-json ./wave1_report.json

# 一键批量视频/图像体检 + 抽帧拼图质检（自动适配 2s 短视频、竖屏 9:16 及 PNG/JPG 图像）
python scripts/qc_contact_sheet.py ./outputs --time 2.5 --cols 5 --out ./qc_contact_sheet.jpg
```

---

## 常见问题排查（FAQ）

1. **浏览器直接访问 `/task-logs` 报 HTTP 500？**
   `/task-logs` 是前端 SPA 路由，必须先打开首页后**点击顶部导航栏「任务日志」**进入，切勿直接粘贴 URL 访问。
2. **真真 AI MCP 返回 `401 Unauthorized`？**
   MCP 需要的是在 [https://www.zzai.app/console/agent-connect](https://www.zzai.app/console/agent-connect) 创建的专属 **Agent Token**，**不是**普通 `/v1/responses` 接口的 `sk-...` API Key；两者不可混用。可用 `python scripts/install_zzai_mcp.py --verify-only --token "..."` 快速自检。
3. **点击 VibeX `宽审核` 后卡住不动？**
   首次开启 `宽审核` 会弹出 **5 秒倒计时**的免责声明弹窗，必须等待 5 秒后勾选同意并点击「同意」。
4. **Antigravity 写入 `mcp_config.json` 后看不到 `zzai` 工具？**
   在 Antigravity 右上角打开 `...` → `MCP Servers` 刷新列表（若走 OAuth 方式，在此完成网页授权即可）。
5. **连接 `https://www.zzai.app/mcp` 超时？**
   可通过 `--url https://api.seedance.nz/mcp` 切换至官方备用镜像端点。

---

## 目录结构

```text
RH-Vibex-T8-AutoMatic/
├── README.md                                # 项目说明、双引擎对比、安装与 FAQ
├── SKILL.md                                 # Agent Skill 主指令（含首次使用引擎选择路由）
├── LICENSE                                  # MIT 开源协议
├── requirements.txt                         # Python 依赖（requests / Pillow）
├── config.example.json                      # 本地配置模板（无真实密钥）
├── .gitignore                               # 严密屏蔽密钥、Token、MCP 配置、压缩包与大媒体
├── references/
│   ├── zzai-mcp-guide.md                    # 真真 AI (ZZAI) 官方 MCP 接入、23 工具与排错手册
│   ├── seedance-suno-v6-guide.md            # Seedance / 真真 AI · Suno v6 音乐生成 API 指南
│   ├── full-platform-catalog.md             # VibeX V5.1 全功能参数目录（12视频+17生图+4音频+分镜/MCP）
│   ├── subagent-templates.md                # 输入/输出契约 + 资产库/视频/生图/音频/分镜子代理模板
│   └── prompt-engineering-playbook.md       # 中英视频口播 / 生图 / 音频工作台提示词避坑手册
└── scripts/
    ├── install_zzai_mcp.py                  # 真真 AI MCP 一键安全本地安装与 --verify 校验脚本
    ├── suno_v6_generate.py                  # Suno v6 音乐一键生成 + BPM/Drop 节拍分析脚本
    ├── vibex_wave_postprocess.py            # 并发下载 + 去重积分查询 + Topaz 1080P 超分
    └── qc_contact_sheet.py                  # 视频/图像批量体检 + 抽帧拼图质检
```

---

## 致谢与交流

- **作者**：T8star
- **B站主页**：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)
- **VibeX 应用地址**：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)
- **真真 AI Agent 接入控制台**：[https://www.zzai.app/console/agent-connect](https://www.zzai.app/console/agent-connect)
