---
name: vibex-t8star-automation
description: >-
  By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099。
  Production-grade Agent Skill for automating RunningHub VibeX (T8star 辉光版: Wan 3.0,
  Seedance 2.5, Magi 2, GPT Image 2.5) end-to-end batch video generation via browser
  automation + Python post-processing. Covers single-batch 资产库 pre-upload (eliminating
  repeated file-upload popups), strict sequential `@图片1`/`@图片2`/`@图片3`/`@音频1` slot
  binding, 3–5 clip concurrent wave batching with fresh per-wave browser subagents,
  direct MP4 URL extraction (bypassing inline video-tab download traps), optional
  RunningHub OpenAPI v2 exact `chargedPoint` cost reporting and Topaz 1080P (`plus` 48G)
  upscaling, and automated `ffprobe` + contact-sheet QC.
---

By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

# VibeX 自动化批量视频生产 Skill（T8star 辉光版）

本 Skill 沉淀了一整套经过 50+ 条成片实战验证的 **VibeX（T8star 辉光版）浏览器自动化 + Python 并发后处理** 标准作业流程，适用于 Antigravity、Claude Code、Codex、Cursor、OpenClaw 等具备浏览器控制或子代理能力的 AI Agent，将单条手工点击升级为**零重复弹窗、高并发、可追溯积分、自动质检**的工业化批量产线。

---

## 一、应用入口与核心参数规范

- **VibeX 应用入口（T8star 辉光版）**：`https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099`
- **常用模型与推荐档位**：
  - **主力推荐**：`Wan 3.0`（标准版，非高速）+ **`宽审核`** + **`参考生视频`** + **`720P（推荐）`** + **`16:9 横屏`** + **`生成音频 已开启`**
    - 实测支持 `2–23 秒` 连续生成，单条 `6s 720P` 约耗时 `2 分钟` / `268 积分`，`16–19s 720P` 约耗时 `5.5–7 分钟` / `713–846 积分`。
  - **高燃多镜 / 复杂物理特效备选**：`Seedance 2.5` + `宽审核` + `参考生视频`
  - **原生 1080P 电影感备选**：`Magi 2`（`1080p` / `25fps`）+ `宽审核`

---

## 二、六大黄金操作铁律（实战避坑核心）

### 铁律 1：先一次性批量上传到 `资产库`，再全程零弹窗 `从资产库选`
- **绝对不要**在每条生成任务里逐个上传本地文件：不仅每次都会触发宿主浏览器的本地文件上传确认弹窗，而且很多 Agent 沙盒在子代理轮次结束后会自动清空临时 `uploads/` 目录。
- **正确做法**：
  1. 批量任务开始前，把本批次所有参考图（人物照、服装三视图、固定场景图）和参考音频统一整理到一个目录，进入 VibeX 左侧/顶部 **`资产库`（`/assets`）**。
  2. 通过单次多选（`setInputFiles` / `fileChooser.setFiles` 传入全部文件名数组）**一次性批量上传**全部素材，用户只需点**一次**确认弹窗。
  3. 核验 `资产库` 中 `图像` / `音频` 计数器精确增加对应数量后，后续所有生成任务全部点击参考区旁的 **`从资产库选`**，实现 **100% 零弹窗无人值守**！

### 铁律 2：严格先清槽位、再逐张按顺序绑定 `@图片1` / `@图片2` / `@图片3` / `@音频1`
- 在 VibeX `参考生视频` 页面里，如果一次性多选多张图带入，槽位顺序偶尔会发生错位（导致 `@图片1` 和 `@图片2` 互换）。
- **正确做法**：
  1. 提交每一条新任务前，**先清空上一条残留的所有图片与音频槽位**。
  2. 点击 `从资产库选`，**逐张按顺序**选入 `@图片1`（如主体人脸）、`@图片2`（如服装三视图）、`@图片3`（如固定背景机位），再切到 `音频` 标签页选入 `@音频1`（若为纯环境音/不克隆人声的场景，必须确保 `@音频1` 为空）。
  3. 提交前肉眼/DOM 核对每个槽位标签与提示词里的 `@图片1` / `@图片2` / `@图片3` / `@音频1` 完全对应。

### 铁律 3：按「波次（Wave）」3–5 条并发提交 + 每波新建独立浏览器子代理
- VibeX `生成队列` 支持 **3–5 条任务并发生成**（无需等上一条出片即可连续提交下一条，整体提速 3–4 倍）：
  - `15–23 秒` 长口播建议 **每波 3–4 条并发**；
  - `5–10 秒` 短镜头建议 **每波 5 条并发**。
- **防上下文截断**：单个长生命周期浏览器子代理超过 ~400–500 步容易发生历史截断；**每波任务务必新启一个干净的浏览器子代理**，并把长提示词写入外部 JSON / TXT 规划文件，让子代理通过只读文件工具读取，避免在聊天消息里塞入超长 prompt。

### 铁律 4：提取 `rhTaskId` + 直链 `output_url` 用 Python 并发下载（绕过浏览器内联播放陷阱）
- 在 VibeX `我的作品库` 点击 `下载` 时，CDN（`rh-images.xiaoyaoyou.com` 等）的 MP4 响应有时不带 `Content-Disposition: attachment`，浏览器会直接在新标签页**内联播放视频**而不触发文件下载事件，导致自动化脚本误判下载失败。
- **根治方案**：
  1. 浏览器子代理只需在 `我的作品库` 等本波全部任务变为 **`已完成`（`SUCCESS`）**；
  2. 直接从作品卡片的 `<video src>`、下载链接 `href` 或页面网络响应中采集每条任务的 **`rhTaskId`** 和 **`output_url`**（`.mp4` 直链），输出结构化 JSON 清单；
  3. 回到宿主机执行本 Skill 内置脚本 [scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py)，3 秒并发下载全部 MP4 并校验文件完整性！

### 铁律 5：精确积分账单查询 & 可选 Topaz 1080P 高清超分（必须 `plus` 48G）
- 本 Skill 内置脚本 [scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py) 支持在下载同时完成：
  1. **精确积分查询**：用每条 VibeX 的 `rhTaskId` 调用 RunningHub OpenAPI v2（`POST https://www.runninghub.cn/openapi/v2/query`），返回精确的 `usage.chargedPoint`（积分消耗）、`taskCostTime`（耗时）与 `consumeMoney`。
  2. **可选 Topaz 1080P 超分**（`--upscale-1080p`）：调用 RunningHub Topaz Video 应用（`2098790412247982081`，`Iris [iris-3]`，`1920×1080`），**必须指定 `instanceType="plus"`（48G 显存，单条 60–110 秒约 ¥0.13–¥0.23）**，严禁使用 `default`（24G 易卡死超 20 分钟）。
- **安全规范**：脚本仅从环境变量 `RUNNINGHUB_API_KEY` 或本地未入库的 `--config` JSON 读取 Key，**严禁把任何个人 API Key 写入代码、提示词或 Git 仓库**。

### 铁律 6：自动抽帧拼图质检 + 音轨核查
- 每波下载完成后，立刻运行 [scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py) 批量检查分辨率/帧率/音轨完整度（`ffprobe`），并把本波全部视频的第 `2.5s` 帧拼成一张横向核验长图（Contact Sheet）供 Agent 视觉模型一眼过检（人脸一致性、服装/场景是否串位、有无字幕水印异常）。
- 若涉及关键中文专有名词口播，超分前先用 `ffmpeg` 抽 MP3 听检，确认无误读、无开头旁白再进超分与成片归档。

---

## 三、标准端到端执行流程

```mermaid
flowchart LR
    A["1. 整理并核验素材<br/>生成接触表确认无错图"] --> B["2. 资产库一次多选批量上传<br/>用户仅点 1 次确认"]
    B --> C["3. 编写 wave_prompts.json<br/>拆分为 3-5 条/波"]
    C --> D["4. 新启浏览器子代理<br/>从资产库选 + 并发提交本波"]
    D --> E["5. 等待全部已完成<br/>回传 rhTaskId + output_url"]
    E --> F["6. vibex_wave_postprocess.py<br/>并发下载 + 查积分 + 可选 1080P"]
    F --> G["7. qc_contact_sheet.py<br/>ffprobe + 抽帧长图质检"]
    G --> H{"还有下一波?"}
    H -- 是 --> D
    H -- 否 --> I["8. 汇总全部成片清单与总积分账单"]
```

---

## 四、内置脚本与参考模板

- **并发下载 + 积分查询 + Topaz 1080P 超分脚本**：[scripts/vibex_wave_postprocess.py](./scripts/vibex_wave_postprocess.py)
  ```bash
  # 仅并发下载本波 MP4（无需 API Key）
  python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs

  # 并发下载 + 查精确消耗积分（需设置 RUNNINGHUB_API_KEY 环境变量或 --config）
  python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points

  # 并发下载 + 查积分 + 同步 Topaz 1080P (plus 48G) 超分
  python scripts/vibex_wave_postprocess.py wave1.json --out-dir ./outputs --query-points --upscale-1080p
  ```
- **批量抽帧长图 & 音画流质检脚本**：[scripts/qc_contact_sheet.py](./scripts/qc_contact_sheet.py)
  ```bash
  python scripts/qc_contact_sheet.py ./outputs --time 2.5 --out ./qc_sheet.jpg
  ```
- **浏览器子代理标准 Prompt 模板库**：[references/subagent-templates.md](./references/subagent-templates.md)
- **Wan 3.0 / Seedance 2.5 提示词避坑手册**：[references/prompt-engineering-playbook.md](./references/prompt-engineering-playbook.md)
- **配置模板（不含任何真实 Key）**：[config.example.json](./config.example.json)
