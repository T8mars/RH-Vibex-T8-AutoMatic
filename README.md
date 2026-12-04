# RH-Vibex-T8-AutioMatic

> **By T8star，B站：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)，vibex应用地址：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)**

一套可直接交给 AI Agent（Antigravity / Claude Code / Codex / Cursor / OpenClaw 等）调用的 **VibeX（T8star 辉光版 V5.1）& 真真 AI（ZZAI MCP）双引擎全功能自动化生产 Skill 与工具包**。

- **首次使用智能路由**：Agent 启动 Skill 时会**先询问你本次使用 VibeX 还是真真 AI**；选 VibeX 走零弹窗浏览器批量自动化（免 API Key），选真真 AI 则自动引导提供 API Key / Agent Token 并一键安装配置官方 MCP！

---

## 双引擎全平台能力一览

### 引擎 1：RunningHub VibeX（T8star 辉光版 V5.1 · 浏览器自动化）
- **视频生成（12 款模型）**：`Wan 3.0 / 高速`、`SD2.5 标准版 / Fast`、`SD2.0 标准版 / Fast / Mini`、`Magi 2`、`Kling 4.0`、`Vidu Q4`、`Flux3 Video`（含 `视频续生` & `草稿增强`）、`MiniMax H3`。
- **图像生成与编辑（17 款模型 · `图像编辑`）**：`GPT-2.6 Sunburst/Flare` & `GPT-2.5`（支持**透明底 PNG/SVG**）、`Seedream 5.5`（支持**`图层分解` 2–100 层 + 文字层识别**）、`Qwen-Image-3 / Pro`（**单次批量 1–6 张 + 强中文文字**）、`Nano-Banana-Pro / 2 / 2.1`、`MAI 2.7 / Flash`、`GPT-Image-2`、`Seedream V5 Pro`、`香蕉Lite`。
- **独立音频工作台（`音频生成` · V5.1 新增）**：支持 `国内 Doubao` / `海外宽审 Dola` 双线路、`0 / 5` 并发，内置 **4 大模式**：`音频生成`（人声/音效/音乐最长 6 分钟）、`视频配音`、`视频翻配`（**30 国语言 + `.srt` 字幕**）、`音频分轨`（拆人声/BGM/音效最多 6 轨）。
- **剧本分镜 & 广场 & 资产库**：对话式 `剧本分镜导演`、资产库一次批量零弹窗上传、`作品广场` 一键复制同款、`/task-logs` SPA 导航避坑。

### 引擎 2：真真 AI（ZhenZhen AI / ZZAI · 官方 MCP 直连）
- **控制台与文档**：[https://www.zzai.app/console/agent-connect](https://www.zzai.app/console/agent-connect)（MCP 端点：`https://www.zzai.app/mcp`）
- **23 个官方 MCP 工具**：覆盖 400+ 模型检索、生成前 `estimate_cost` 精确估价、生图 / 视频 / 音频生成、本地素材上传与 URL 导入、以及 12 个无限画布工作流工具。
- **一键本地安装脚本**：
  ```bash
  # 安装到 Google Antigravity（写入 ~/.gemini/config/mcp_config.json，绝不入库）
  python scripts/install_zzai_mcp.py --client antigravity --token "YOUR_ZZAI_API_KEY"

  # 同样支持 Cursor / Claude Code / Codex / 通用 stdio 桥接
  python scripts/install_zzai_mcp.py --client cursor --token "YOUR_ZZAI_API_KEY"
  python scripts/install_zzai_mcp.py --client claude-code --token "YOUR_ZZAI_API_KEY"
  python scripts/install_zzai_mcp.py --client codex --token "YOUR_ZZAI_API_KEY"
  ```

---

## 快速安装 Skill 到你的 Agent

### 方式 1：Git 克隆到 Skills 目录

**Antigravity / Codex / 通用 `.agents/skills`：**
```bash
git clone https://github.com/T8mars/RH-Vibex-T8-AutioMatic.git ~/.agents/skills/vibex-t8star-automation
```

**Claude Code（`~/.claude/skills`）：**
```bash
git clone https://github.com/T8mars/RH-Vibex-T8-AutioMatic.git ~/.claude/skills/vibex-t8star-automation
```

**项目级 Skill（仅当前工作区生效）：**
```bash
git clone https://github.com/T8mars/RH-Vibex-T8-AutioMatic.git ./.agents/skills/vibex-t8star-automation
```

### 方式 2：使用独立分享 ZIP 包
解压 `RH-Vibex-T8-AutioMatic-skill.zip`，将里面的 `vibex-t8star-automation` 文件夹放到上述任意 `skills/` 目录即可自动加载。

---

## Python 辅助脚本用法

### 1. 安装依赖
```bash
pip install requests pillow
```
*(质检脚本 `qc_contact_sheet.py` 需本机已安装 `ffmpeg` / `ffprobe` 并加入 `PATH`。)*

### 2. 安全配置提示（零硬编码密钥）

> **安全提示**：本仓库不含任何真实 API Key / Agent Token；请仅通过环境变量或本机未入库的 `config.json` / `~/.gemini/config/mcp_config.json` 保管凭据，切勿提交到公开仓库！

```bash
# VibeX 并发下载（无需 API Key）
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs

# VibeX 并发下载 + 精确积分查询 + Topaz 1080P 超分（需 RUNNINGHUB_API_KEY 环境变量或 --config）
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points --upscale-1080p

# 一键批量 ffprobe 体检 + 2.5s 抽帧长图质检
python scripts/qc_contact_sheet.py ./outputs --time 2.5 --cols 5 --out ./qc_contact_sheet.jpg
```

---

## 目录结构

```text
RH-Vibex-T8-AutioMatic/
├── README.md                                # 项目说明与双引擎安装文档
├── SKILL.md                                 # Agent Skill 主指令（含首次使用引擎选择路由）
├── config.example.json                      # 本地配置模板（无真实密钥）
├── .gitignore                               # 屏蔽 config.json、.env、大视频等文件
├── references/
│   ├── zzai-mcp-guide.md                    # 真真 AI (ZZAI) 官方 MCP 接入与 23 工具手册
│   ├── full-platform-catalog.md             # VibeX V5.1 全功能参数目录（12视频+17生图+4音频+分镜/MCP）
│   ├── subagent-templates.md                # 资产库 / 视频 / 生图 / 音频 子代理标准提示词模板
│   └── prompt-engineering-playbook.md       # Wan 3.0 / Seedance 2.5 提示词避坑手册
└── scripts/
    ├── install_zzai_mcp.py                  # 真真 AI MCP 一键安全本地安装脚本
    ├── vibex_wave_postprocess.py            # 并发下载 + 积分查询 + Topaz 1080P 超分
    └── qc_contact_sheet.py                  # ffprobe 音画体检 + 抽帧拼图质检
```

---

## 致谢与交流

- **作者**：T8star
- **B站主页**：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)
- **VibeX 应用地址**：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)
- **真真 AI Agent 接入控制台**：[https://www.zzai.app/console/agent-connect](https://www.zzai.app/console/agent-connect)
