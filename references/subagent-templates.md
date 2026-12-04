# VibeX 浏览器子代理标准提示词模板库

> By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

在支持浏览器子代理（如 Antigravity `browser` subagent / Playwright / MCP Browser）的 Agent 环境中，直接套用以下三份模板，可稳定跑完 30+ 条大批量任务。

---

## 模板 1：资产库一次批量上传子代理（用户只点一次确认）

> **前置准备**：先把本批次全部参考图/参考音频放进浏览器子代理的上传暂存目录（如 `uploads/`），用英文或带序号前缀命名（如 `A01_subject.jpg`、`bg_front.jpg`、`voice_ref.wav`），方便后续在 `资产库` 精准检索。

```text
Your ONLY task is to batch-upload ALL staged reference assets in ONE SINGLE multi-file upload into VibeX 资产库 so the user only approves ONE single confirmation dialog.

Target URL:
https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099 -> open `资产库` (`/assets`).

Files to upload in ONE single `setInputFiles` / `fileChooser.setFiles` call (bare filenames array):
["A01_ref.jpg", "A02_ref.jpg", "..."]

Steps:
1. Open `资产库` (`图像` tab or `音频` tab). Record the BEFORE count.
2. Locate the multi-file `<input type="file" multiple>` or click the upload button and pass ALL filenames in ONE single array. Do NOT upload one by one!
3. Wait until all uploads show `已完成` and verify the AFTER count increased by the exact file count.
4. Confirm all expected filenames appear in `资产库` and attach a final screenshot. Do NOT start video generation in this turn.
```

---

## 模板 2：单波次（Wave）3–5 条并发视频生成子代理

> **前置准备**：把本波任务的提示词与素材名写入外部 JSON 文件（例如 `prompts_manifest.json`），避免聊天窗口传递超长文本。每波使用一个**全新浏览器子代理**，防止单子代理步数超限被截断。

```text
You are generating Wave <N> (<K> clips: <IDs>) concurrently on VibeX using ONLY assets ALREADY uploaded in `资产库` (ZERO local file uploads!).

Target URL:
https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Locked Settings (verify for EVERY clip):
- Model: `Wan 3.0` (standard, NOT `Wan 3.0 高速`)
- Audit / Moderation: `宽审核`
- Mode: `参考生视频`
- Resolution: `720P（推荐）`
- Aspect Ratio: `16:9 横屏`
- Duration: `<duration> 秒`
- Audio toggle: `生成音频 已开启`

Step 0: Read Prompt Manifest
Read `<path/to/prompts_manifest.json>` and extract entries for this wave.

Step 1: Submit ALL clips in this wave concurrently (one right after another without waiting for previous clips to finish)
For each clip:
1. Clear ALL leftover image/audio reference slots from the previous clip first!
2. Click `从资产库选` and pick each required image SEQUENTIALLY one by one so slot labels strictly match:
   - `@图片1` = <image1 asset filename>
   - `@图片2` = <image2 asset filename> (if used)
   - `@图片3` = <image3 asset filename> (if used)
   - `@音频1` = <audio asset filename> (or leave EMPTY if no voice cloning!)
3. Paste the exact verbatim prompt from the manifest.
4. Confirm model, `宽审核`, resolution, aspect ratio, duration, audio toggle, and slot labels -> Submit!
5. Record the returned `rhTaskId`.

Step 2: Wait for Completion & Extract Direct MP4 URLs (Do NOT fight browser download popups!)
- Monitor `我的作品库` calmly until all clips in this wave show `已完成` (`SUCCESS`).
- Extract each clip's `rhTaskId` and direct `.mp4` `output_url` (from card `<video src>`, network API response, or download href).
- Return a clean JSON array matching the Wave Manifest schema below, plus a final screenshot of `我的作品库`.
```

---

## 模板 3：Wave 结果 JSON 契约（`vibex_wave_postprocess.py` 直接消费）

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
