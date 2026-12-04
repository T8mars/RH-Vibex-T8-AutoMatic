# RH-Vibex-T8-AutioMatic

> **By T8star，B站：[https://space.bilibili.com/385085361](https://space.bilibili.com/385085361)，vibex应用地址：[https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099](https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099)**

一套可直接交给 AI Agent（Antigravity / Claude Code / Codex / Cursor / OpenClaw 等）调用的 **VibeX（T8star 辉光版）自动化批量视频生成 Skill 与工具包**。

经过 **50+ 条真实晚会串场与群像视频** 实战打磨，彻底解决自动化操作 VibeX 时常见的「反复弹出上传确认」「多图参考槽位乱序」「浏览器下载变内联播放」「长对话子代理步数超限」「口播变旁白/生僻字误读」等痛点。

---

## 核心特性

- **资产库一次批量入库，后续全程零弹窗**：所有参考图与音频通过 `资产库` 单次多选批量上传，后续任务全部走 `从资产库选`。
- **严格槽位绑定防串图**：强制先清空旧槽位，再逐张顺序绑定 `@图片1` / `@图片2` / `@图片3` / `@音频1`。
- **3–5 条波次并发加速**：支持按波次（Wave）并发提交任务，每波新启独立干净的浏览器子代理，稳定跑完 30+ 条大批量任务。
- **直链并发下载，绕过浏览器内联播放卡死**：子代理回传 `rhTaskId` + `output_url`，由 `scripts/vibex_wave_postprocess.py` 并发下载到本地。
- **可选 RunningHub 精确积分查询 & Topaz 1080P 超分**：自动查询每条任务的精确 `chargedPoint`，并支持一键 `plus` 48G Topaz 1080P 高清放大。
- **自动 `ffprobe` + 抽帧拼图质检**：`scripts/qc_contact_sheet.py` 一键检查分辨率/帧率/音轨并拼出多图总览长图。

---

## 快速安装到你的 Agent

### 方式 1：直接通过 Git 克隆到 Skills 目录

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
解压 `RH-Vibex-T8-AutioMatic-skill.zip`，将里面的 `vibex-t8star-automation` 文件夹放到上述任意 `skills/` 目录即可自动被 Agent 发现。

---

## Python 辅助脚本用法

### 1. 安装依赖
```bash
pip install requests pillow
```
*(质检脚本 `qc_contact_sheet.py` 需本机已安装 `ffmpeg` / `ffprobe` 并加入 `PATH`。)*

### 2. 配置 API Key（仅查询精确积分 / Topaz 1080P 超分时需要）

> **安全提示**：本仓库不含任何真实 API Key，请勿将你的 `config.json` 或密钥提交到公开仓库！

你可以选择以下任意一种方式提供 RunningHub API Key：
- **方式 A（推荐，环境变量）**：
  ```bash
  # PowerShell
  $env:RUNNINGHUB_API_KEY="YOUR_RUNNINGHUB_API_KEY"
  # Bash / Zsh
  export RUNNINGHUB_API_KEY="YOUR_RUNNINGHUB_API_KEY"
  ```
- **方式 B（本地配置文件，已被 `.gitignore` 忽略）**：
  复制 `config.example.json` 为 `config.json`，填入你自己的 `api_key`。

### 3. 运行波次后处理脚本
```bash
# 仅并发下载本波 MP4（完全不需要 API Key）
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs

# 并发下载 + 查询每条精确消耗积分
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points

# 并发下载 + 查积分 + Topaz Video 1080P (plus 48G) 并发超分
python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points --upscale-1080p
```

### 4. 一键批量抽帧质检
```bash
python scripts/qc_contact_sheet.py ./outputs --time 2.5 --cols 5 --out ./qc_contact_sheet.jpg
```

---

## 目录结构

```text
RH-Vibex-T8-AutioMatic/
├── README.md                                # 项目说明与安装文档
├── SKILL.md                                 # Agent Skill 主指令文件（核心工作流）
├── config.example.json                      # 本地配置模板（无真实密钥）
├── .gitignore                               # 屏蔽 config.json、.env、大视频等文件
├── references/
│   ├── subagent-templates.md                # 资产库批量上传 & 波次并发生成子代理模板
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
