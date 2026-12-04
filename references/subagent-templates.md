# VibeX 浏览器子代理标准提示词模板库（视频 / 生图 / 音频 / 资产库）

> By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

在支持浏览器子代理（如 Antigravity `browser` subagent / Playwright / MCP Browser）的 Agent 环境中，直接套用以下五份模板，覆盖 VibeX V5.1 **资产库上传、视频并发波次、批量生图/图层分解、独立音频工作台** 全流程。

---

## 模板 1：资产库一次批量上传子代理（用户只点一次确认）

> **前置准备**：先把本批次全部参考图/参考音频放进浏览器子代理的上传暂存目录（如 `uploads/`），用带序号前缀命名（如 `A01_subject.jpg`、`bg_front.jpg`、`voice_ref.wav`）。

```text
Your ONLY task is to batch-upload ALL staged reference assets in ONE SINGLE multi-file upload into VibeX 资产库 so the user only approves ONE single confirmation dialog.

Target URL:
https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099 -> click `资产库` (`/assets`).

Files to upload in ONE single `setInputFiles` / `fileChooser.setFiles` call (bare filenames array):
["A01_ref.jpg", "A02_ref.jpg", "..."]

Steps:
1. Open `资产库` (`图像` / `视频` / `音频` tab). Record the BEFORE count.
2. Locate the multi-file `<input type="file" multiple>` or click the upload button and pass ALL filenames in ONE single array. Do NOT upload one by one!
3. Wait until all uploads show `已完成` and verify the AFTER count increased by the exact file count.
4. Confirm all expected filenames appear in `资产库` and attach a final screenshot. Do NOT start generation in this turn.
```

---

## 模板 2：视频生成 · 单波次 3–5 条并发子代理

> **前置准备**：把本波提示词写入外部 JSON（如 `prompts_manifest.json`）。每波新启一个**全新浏览器子代理**防步数截断。

```text
You are generating Video Wave <N> (<K> clips: <IDs>) concurrently on VibeX using ONLY assets ALREADY uploaded in `资产库` (ZERO local file uploads!).

Target URL:
https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Locked Settings (verify for EVERY clip):
- Model: `Wan 3.0` (or `SD2.5标准版` / `Magi 2` / `Kling 4.0` / `Vidu Q4` / `Flux3 Video`)
- Audit: `宽审核` (if a 5-second `用户须知及免责申明` modal pops up, wait 5s -> check consent -> click `同意`)
- Mode: `参考生视频` (or `文字生视频` / `图片生视频` / `视频续生`)
- Resolution: `720P（推荐）` | Aspect Ratio: `16:9 横屏` | Duration: `<N> 秒` | Audio: `生成音频 已开启`

Step 0: Read `<path/to/prompts_manifest.json>` via `read_file`.

Step 1: Submit ALL clips in this wave concurrently (one right after another!)
For each clip:
1. Clear ALL leftover image/video/audio reference slots from the previous clip first!
2. Click `从资产库选` and pick each required asset SEQUENTIALLY one by one so slot labels strictly match `@图片1`, `@图片2`, `@图片3`, `@音频1` (leave `@音频1` EMPTY if no voice cloning!).
3. Paste the exact verbatim prompt (do NOT click `AI 优化提示词`!).
4. Verify settings & slot order -> click `生成视频` -> record `rhTaskId`.

Step 2: Wait for Completion & Extract Direct MP4 URLs (Do NOT fight browser download dialogs!)
- Monitor `我的作品库` / `生成队列` until all clips show `已完成` (`SUCCESS`).
- Extract each clip's `rhTaskId` and direct `.mp4` `output_url`.
- Return a clean JSON array matching Template 5 + final screenshot.
```

---

## 模板 3：生图 / 透明底 / 图层分解并发子代理（`图像编辑` 标签页）

> 适用于 `GPT-2.6 Sunburst/Flare`（支持透明背景 PNG/SVG）、`Qwen-Image-3`（单次 1–6 张、强中文排版）、`Seedream 5.5`（支持 `图层分解` 2–100 层）、`Nano-Banana-Pro/2.1` 等 17 款图像模型。

```text
You are generating Image Wave <N> (<K> jobs) on VibeX `图像编辑` tab using ONLY `资产库` references (if any; 0 references = 文生图).

Target URL:
https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099 -> click workspace tab `图像编辑`.

Locked Settings:
- Image Model: `<e.g. Qwen-Image-3 / GPT-2.6 Sunburst / Nano-Banana-2.1 / Seedream 5.5>`
- If using `Seedream 5.5 宽审` or `宽审核`: wait 5s on `用户须知及免责申明` modal -> check box -> click `同意`.
- Resolution & Aspect Ratio: `<e.g. 2K, 16:9>`
- Special Options: `<e.g. 背景: 透明 + 格式: PNG for GPT-2.6 | 出图数量: 4 for Qwen-Image-3 | 能力模式: 图层分解 for Seedream 5.5>`

Steps:
1. Clear previous reference images (if any). For 图生图/多图融合/图层分解, click `从资产库选` in strict order; for 文生图, keep 0 reference images.
2. Paste exact prompt from `<path/to/image_prompts.json>` (do NOT click `AI 优化提示词`!).
3. Click `生成图像` (can submit multiple jobs concurrently within queue limit).
4. Wait until all jobs reach `已完成` (`SUCCESS`), extract each job's `rhTaskId` and direct image `output_url` (`.png` / `.jpg` / `.webp`), and return a clean JSON array + screenshot.
```

---

## 模板 4：独立音频工作台子代理（`音频生成` 标签页 · 4 大子模式）

> 适用于 V5.1 独立 `音频工作台`：`音频生成`（最长 6 分钟人声/音效/音乐）、`视频配音`、`视频翻配`（30 国语言 + `.srt`）、`音频分轨`（拆人声/BGM/音效最多 6 轨）。

```text
You are running Audio Job(s) on VibeX `音频工作台` using ONLY pre-uploaded `资产库` media (ZERO local file uploads!).

Target URL:
https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099 -> click workspace tab `音频生成`.

Locked Settings:
- Route: `国内` (`Doubao 标准线路`) OR `海外宽审` (`Dola 宽审核线路`)
- Sub-Mode: `<音频生成 | 视频配音 | 视频翻配 | 音频分轨>`
- Inputs (pick via `从资产库选`):
  - For `音频生成`: prompt (≤5000 chars) + optional ref audio (0–6, wav/mp3) OR 1 ref image + `语速`/`音量`/`音调` + format (`wav`/`mp3`) + sample rate (`44100`/`48000 Hz`).
  - For `视频配音`: 1 ref video (`mp4/mov`) + `配音台词` + optional 0–6 ref voice clips + speed/vol/pitch + format.
  - For `视频翻配`: 1 speech video (`mp4/mov`) + target language (from 30 languages) + `对白增强` (`关闭/低/中/高`) + optional `.srt`.
  - For `音频分轨`: 1 mixed audio (`wav/mp3`, ≤90MB) + `分轨说明` (up to 6 tracks) + format (`wav`/`mp3`) + sample rate.

Steps:
1. Select Route and Sub-Mode, clear any previous inputs, attach references from `资产库`, configure parameters, and click the submit button (`生成音频生成` / `生成视频配音` / `生成视频翻配` / `生成音频分轨`, queue supports up to 5 concurrent jobs).
2. Wait until `已完成` (`SUCCESS`), collect `rhTaskId` and direct audio/video `output_url`(s), and return clean JSON + screenshot.
```

---

## 模板 5：Wave 结果 JSON 契约（`vibex_wave_postprocess.py` 直接消费）

```json
[
  {
    "id": "C01",
    "output_filename": "C01_demo_720p.mp4",
    "rhTaskId": "2128561896230106880",
    "output_url": "https://rh-images.xiaoyaoyou.com/.../example.mp4",
    "status": "SUCCESS"
  },
  {
    "id": "C02",
    "output_filename": "C02_demo_720p.mp4",
    "rhTaskId": "2128562044083530240",
    "output_url": "https://rh-images.xiaoyaoyou.com/.../example2.mp4",
    "status": "SUCCESS"
  }
]
```
