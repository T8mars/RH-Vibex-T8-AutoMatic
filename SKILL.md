---
name: vibex-t8star-automation
description: >-
  By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099。
  Production-grade Agent Skill for automating RunningHub VibeX (T8star 辉光版 V5.1) across
  ALL platform capabilities via browser automation + Python post-processing: 12 Video
  models (Wan 3.0, SD2.5/2.0, Magi 2, Kling 4.0, Vidu Q4, Flux3 Video, MiniMax H3),
  17 Image models (`图像编辑`: GPT-2.6 transparent PNG/SVG, Seedream 5.5 图层分解,
  Qwen-Image-3 batch 1-6, Nano-Banana, MAI 2.7), Standalone Audio Workbench (`音频生成`:
  text/ref audio gen, 视频配音, 30-language 视频翻配, 6-track 音频分轨), Storyboard
  Director (`剧本分镜`), Asset Library (`资产库` single-batch pre-upload), Plaza (`作品广场`
  one-click clone), Task Logs SPA navigation, and built-in External MCP (`/agent-access`).
  Includes 3-5 clip concurrent wave batching, direct URL Python downloading, optional
  RunningHub OpenAPI v2 exact `chargedPoint` reporting & Topaz 1080P (`plus` 48G)
  upscaling, and automated `ffprobe` + contact-sheet QC.
---

By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

# VibeX 全功能自动化生产 Skill（T8star 辉光版 V5.1）

本 Skill 沉淀了一整套经过 50+ 条成片实战 + 全界面逐项勘察验证的 **VibeX（T8star 辉光版 V5.1）浏览器自动化 + Python 并发后处理** 标准作业流程，覆盖平台内 **视频生成（12 模型）、图像生成与编辑（17 模型含透明底/图层分解）、独立音频工作台（4 大音频模式）、剧本分镜、资产库、作品广场与任务日志** 全部功能，适用于 Antigravity、Claude Code、Codex、Cursor、OpenClaw 等 AI Agent。

---

## 一、应用入口与全功能速查（完整参数表见 [full-platform-catalog.md](./references/full-platform-catalog.md)）

- **VibeX 应用入口（T8star 辉光版 V5.1）**：`https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099`
- **五大核心工作区标签页**：
  1. **视频生成**（`参考生视频` / `文字生视频` / `图片生视频` / `视频续生` / `草稿增强`）：
     - **12 款视频模型**：`Wan 3.0` / `Wan 3.0 高速`（主力推荐：`720P` + `宽审核` + `2–30s` + 10 图/5 视/5 音）、`SD2.5标准版`（最多 30 图 + 10 视 + 10 音，`480p–4K`）、`SD2.5 Fast`、`SD2.0标准版/Fast/Mini`（含 `原生 1080p`/`原生 4K`）、`Magi 2`（原生 `1080p` 含音效）、`Kling 4.0`（无水印）、`Vidu Q4`（12 图，`540p–4K`）、`Flux3 Video`（独有 `视频续生` / `草稿增强` 与 `审核容忍度 0–4`）、`MiniMax H3`（`2K`）。
  2. **图像生成与编辑**（`图像编辑` 标签页 · 0 图=文生图，1–N 图=图生图/融合/编辑）：
     - **17 款图像模型**：`GPT-2.6 Sunburst/Flare` & `GPT-2.5`（支持**透明背景 PNG/SVG** 与自定义尺寸）、`Seedream 5.5`（支持**`图层分解` 2–100 层 + OCR 识别文字层**）、`Qwen-Image-3 / Pro`（**强中文文字 + 单次 1–6 张批量出图**）、`Nano-Banana-Pro / 2 / 2.1`（高审美/14 图参考/超宽画幅）、`MAI 2.7 / Flash`（16 图参考）、`GPT-Image-2`、`Seedream V5 Pro`、`香蕉Lite`。
  3. **独立音频工作台**（`音频生成` 标签页 → `音频工作台`，支持 `国内 Doubao` / `海外宽审 Dola` 双线路，`0 / 5` 并发）：
     - **4 大音频子模式**：① `音频生成`（人声/音效/音乐最长 6 分钟，支持 6 段参考音或 1 张参考图 + 语速/音量/音调）；② `视频配音`（1 段视频 + 台词 + 6 段参考音色）；③ `视频翻配`（**30 国语言一键翻译配音** + 对白增强 + 可选 `.srt` 字幕）；④ `音频分轨`（1 段混音按指令拆人声/BGM/音效最多 6 轨）。
  4. **剧本分镜 & 趣味剧本**（`剧本分镜`、`世界杯剧本`）：
     - 对话式分镜导演（9 张参考图 + `GPT-Image-2` 串行出分镜 + 一键送视频生成）。
  5. **资产库 / 作品广场 / 任务日志 / 外部助手**：
     - `资产库`（`/assets`）：全平台统一素材库（图像/视频/音频/收藏 + 搜索）。
     - `作品广场`（`/plaza`）：发现热门作品，点开支持 **`一键复制同款，去首页生成`**。
     - `任务日志`（`/task-logs`）：⚠️ **仅支持点击顶部导航栏 SPA 进入，直接地址栏输入 `/task-logs` 会报 HTTP 500**。
     - `外部助手`（`/agent-access`）：内置 `MCP · 外部助手接入中心`（需个人 API Key；若用本 Skill 的浏览器自动化则**无需消耗独立 API Key 额度**）。

---

## 二、七大黄金操作铁律（实战避坑核心）

### 铁律 1：先一次性批量上传到 `资产库`，后续全程零弹窗 `从资产库选`
- **绝对不要**在每条生成任务里逐个上传本地文件：不仅每次都会触发宿主浏览器的本地文件上传确认弹窗，而且许多 Agent 沙盒在子代理退出后会自动清空临时 `uploads/` 目录。
- **正确做法**：先把本批次全部参考图/视频/音频整理好并做接触表核验，进入 VibeX **`资产库`（`/assets`）**，通过单次多选（`setInputFiles` / `fileChooser.setFiles` 传入全部文件名数组）**一次性批量上传**，用户只需点**一次**确认；核验资产数准确增加后，后续视频/生图/音频/分镜任务全部走 **`从资产库选`**，实现 **100% 零弹窗无人值守**。

### 铁律 2：严清旧槽位 + 逐张按顺序绑定 `@图片1` / `@图片2` / `@图片3` / `@音频1`
- 提交每条新任务前，**必须先清空上一条残留的所有图片/视频/音频槽位**。
- 多图参考时，一次性多选带入可能导致槽位乱序；务必通过 `从资产库选` **逐张按顺序**选入并核对槽位编号与提示词里的 `@图片1/2/3`、`@音频1` 完全一致；不克隆人声时确保 `@音频1` 为空。

### 铁律 3：处理 `宽审核` 5 秒弹窗 & 切勿误点 `AI 优化提示词`
- 首次点击视频或图像的 **`宽审核`**（或 `Seedream 5.5 宽审`）会弹出 **5 秒倒计时 `用户须知及免责申明`**，需等 5 秒结束 → 勾选同意 → 点击 `同意`。
- 提示词框旁的 **`AI 优化提示词`** 会额外调用 LLM 按 Token 扣费，Agent 自己已写好优质提示词时**严禁误点**。

### 铁律 4：按「波次（Wave）」3–5 条并发提交 + 每波新建独立浏览器子代理
- VibeX 视频/生图/音频均支持队列并发（`5` 或 `10` 条，视会员等级）：
  - `15–23 秒` 长视频建议 **3–4 条/波**；`5–10 秒` 短视频/生图/音频建议 **5 条/波**。
- **每波务必新启一个干净的浏览器子代理**，并将长提示词存到外部 JSON/TXT 供子代理读取，避免单子代理步数超 ~450 步触发上下文截断。

### 铁律 5：提取 `rhTaskId` + 直链 `output_url` 用 Python 并发下载（绕过内联播放陷阱）
- 点击 `我的作品库` 的 `下载` 按钮时，CDN MP4/PNG/WAV 有时无 `Content-Disposition: attachment`，浏览器会直接新开标签页内联播放而不触发下载事件。
- **根治方案**：浏览器子代理只负责等本波全部任务到达 **`已完成`（`SUCCESS`）** 并回传每条的 **`rhTaskId`** 与直链 **`output_url`**，由宿主机运行 [scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py) 并发下载到本地。

### 铁律 6：可选精确积分查询 & Topaz 1080P 超分（必须 `plus` 48G）
- [scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py) 支持在下载同时：
  - `--query-points`：调用 RunningHub OpenAPI v2 `/openapi/v2/query` 查询每条 `rhTaskId` 的精确 `chargedPoint` 与耗时；
  - `--upscale-1080p`：调用 Topaz Video 1080P（`2098790412247982081`，`Iris [iris-3]`，**必须 `instanceType="plus"` 48G**，禁用易卡死的 `default` 24G）。
- **零密钥安全规范**：若仅做下载，完全不需要任何 API Key；若启用查积分或超分，仅通过环境变量 `RUNNINGHUB_API_KEY` 或本地未入库 `--config` JSON 读取，**严禁把个人 API Key 写入代码或 Git 仓库**。

### 铁律 7：自动 `ffprobe` + 抽帧接触表质检
- 每波完成后运行 [scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py) 批量体检分辨率/帧率/音轨并拼出核验长图，一眼检查人物像真度、服装/场景一致性与异常水印；关键中文口播在超分前先抽 MP3 听检发音。

---

## 三、标准端到端流程

```mermaid
flowchart LR
    A["1. 选定模块与模型<br/>视频12 / 生图17 / 音频4 / 分镜"] --> B["2. 核验素材并一次批量进资产库<br/>用户仅点 1 次确认"]
    B --> C["3. 编写波次 JSON 提示词清单<br/>3-5 条/波"]
    C --> D["4. 新启浏览器子代理<br/>从资产库选 + 并发提交本波"]
    D --> E["5. 等待全部已完成<br/>采集 rhTaskId + output_url"]
    E --> F["6. vibex_wave_postprocess.py<br/>并发下载 + 可选查积分/超分"]
    F --> G["7. qc_contact_sheet.py<br/>ffprobe + 抽帧拼图质检"]
    G --> H{"还有下一波?"}
    H -- 是 --> D
    H -- 否 --> I["8. 交付全部成片与明细账单"]
```

---

## 四、内置脚本与完整参考文档

- **全平台 V5.1 完整功能与模型参数目录（12 视频 + 17 生图 + 4 音频 + 分镜/广场/MCP）**：[references/full-platform-catalog.md](./references/full-platform-catalog.md)
- **浏览器子代理标准模板库（资产库 / 视频 / 生图 / 音频）**：[references/subagent-templates.md](./references/subagent-templates.md)
- **Wan 3.0 / Seedance 2.5 提示词避坑手册**：[references/prompt-engineering-playbook.md](./references/prompt-engineering-playbook.md)
- **波次并发下载 + 查积分 + Topaz 1080P 超分脚本**：[scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py)
- **批量 `ffprobe` 体检 + 抽帧长图质检脚本**：[scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py)
- **本地配置模板（零真实密钥）**：[config.example.json](./config.example.json)
