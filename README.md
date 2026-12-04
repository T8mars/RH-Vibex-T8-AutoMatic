# RH-Vibex-T8-AutioMatic

> **By T8star，B站：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)，vibex应用地址：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)**

一套可直接交给 AI Agent（Antigravity / Claude Code / Codex / Cursor / OpenClaw 等）调用的 **VibeX（T8star 辉光版 V5.1）全功能自动化生产 Skill 与工具包**。

不仅覆盖经过 **50+ 条成片实战验证的批量视频生成流程**，还完整勘察并内置了 VibeX V5.1 全平台所有功能模块的操作规范（**12 款视频模型 + 17 款生图/编辑模型 + 独立音频工作台 4 大模式 + 剧本分镜 + 资产库 + 作品广场 + 任务日志 + 内置 MCP 接入指南**）。

---

## 支持的全平台功能一览

- **视频生成（12 款模型）**：`Wan 3.0 / 高速`、`SD2.5 标准版 / Fast`、`SD2.0 标准版 / Fast / Mini`、`Magi 2`、`Kling 4.0`、`Vidu Q4`、`Flux3 Video`（含 `视频续生` & `草稿增强`）、`MiniMax H3`。
- **图像生成与编辑（17 款模型 · `图像编辑`）**：`GPT-2.6 Sunburst/Flare` & `GPT-2.5`（支持**透明底 PNG/SVG**）、`Seedream 5.5`（支持**`图层分解` 2–100 层 + 文字层识别**）、`Qwen-Image-3 / Pro`（**单次批量 1–6 张 + 强中文文字**）、`Nano-Banana-Pro / 2 / 2.1`、`MAI 2.7 / Flash`、`GPT-Image-2`、`Seedream V5 Pro`、`香蕉Lite`。
- **独立音频工作台（`音频生成` · V5.1 新增）**：支持 `国内 Doubao` / `海外宽审 Dola` 双线路、`0 / 5` 并发，内置 **4 大模式**：`音频生成`（人声/音效/音乐最长 6 分钟）、`视频配音`、`视频翻配`（**30 国语言 + `.srt` 字幕**）、`音频分轨`（拆人声/BGM/音效最多 6 轨）。
- **剧本分镜 & 趣味短剧本**：对话式 `剧本分镜导演`（串行生图一键转视频）、`世界杯搞笑短剧本`。
- **资产库 / 作品广场 / 任务日志 / 外部助手**：资产库一次性多选零弹窗上传、`作品广场` 一键复制同款、`/task-logs` SPA 导航避坑、`/agent-access` 内置 MCP 说明。

---

## 核心工程亮点

1. **资产库一次批量入库，后续全程零弹窗**：所有参考图/视频/音频单次多选进 `资产库`，后续全部走 `从资产库选`。
2. **严格清槽位 + 逐张顺序绑定**：避免多选乱序导致 `@图片1/2/3/@音频1` 串位，并内置 `宽审核` 5 秒免责声明弹窗处理规范。
3. **3–5 条波次并发 + 每波独立子代理**：稳定跑完 30+ 条大批量任务，不触发长对话上下文截断。
4. **直链并发下载，绕过浏览器内联播放卡死**：子代理采集 `rhTaskId` + `output_url`，由 `scripts/vibex_wave_postprocess.py` 并发拉回本地。
5. **可选 RunningHub 精确积分查询 & Topaz 1080P 超分** + **自动 `ffprobe` & 抽帧长图质检**。

---

## 快速安装到你的 Agent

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

### 2. 配置 API Key（仅查询精确积分 / Topaz 1080P 超分时需要）

> **安全提示**：本仓库不含任何真实 API Key，纯浏览器下载模式完全不需要 API Key；请勿将个人 `config.json` 提交到公开仓库！

- **环境变量（推荐）**：
  ```bash
  # PowerShell
  $env:RUNNINGHUB_API_KEY="YOUR_RUNNINGHUB_API_KEY"
  # Bash / Zsh
  export RUNNINGHUB_API_KEY="YOUR_RUNNINGHUB_API_KEY"
  ```
- **本地配置文件（已被 `.gitignore` 忽略）**：复制 `config.example.json` 为 `config.json` 并填入自己的 `api_key`。

### 3. 运行波次后处理与质检脚本
```bash
# 仅并发下载本波成片（无需 API Key）
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs

# 并发下载 + 查询精确消耗积分
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points

# 并发下载 + 查积分 + Topaz Video 1080P (plus 48G) 并发超分
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points --upscale-1080p

# 一键批量 ffprobe 体检 + 2.5s 抽帧长图质检
python scripts/qc_contact_sheet.py ./outputs --time 2.5 --cols 5 --out ./qc_contact_sheet.jpg
```

---

## 目录结构

```text
RH-Vibex-T8-AutioMatic/
├── README.md                                # 项目说明与安装文档
├── SKILL.md                                 # Agent Skill 主指令文件（全功能工作流）
├── config.example.json                      # 本地配置模板（无真实密钥）
├── .gitignore                               # 屏蔽 config.json、.env、大视频等文件
├── references/
│   ├── full-platform-catalog.md             # VibeX V5.1 全功能参数目录（12视频+17生图+4音频+分镜/MCP）
│   ├── subagent-templates.md                # 资产库 / 视频 / 生图 / 音频 子代理标准提示词模板
│   └── prompt-engineering-playbook.md       # Wan 3.0 / Seedance 2.5 提示词避坑手册
└── scripts/
    ├── vibex_wave_postprocess.py            # 并发下载 + 积分查询 + Topaz 1080P 超分
    └── qc_contact_sheet.py                  # ffprobe 音画体检 + 抽帧拼图质检
```

---

## 致谢与交流

- **作者**：T8star
- **B站主页**：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)
- **VibeX 应用地址**：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)
