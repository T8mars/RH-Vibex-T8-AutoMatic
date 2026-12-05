# Seedance / 真真 AI · Suno v6 音乐生成 API 指南（`suno-generation`）

> By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

- **官方 AI 完整 API 文档**：`https://api.seedance.nz/docs/llms.txt`
- **Base URL**：`https://api.seedance.nz`（切勿重复拼接 `/v1`）
- **实时元数据查询（免鉴权）**：`GET https://api.seedance.nz/api/music/actions`
- **核心鉴权**：`Authorization: Bearer <YOUR_SEEDANCE_API_KEY>`（普通 REST API Key，环境变量 `SEEDANCE_API_KEY`；⚠️ **严禁提交到 Git 仓库**）
- **必坑提醒**：必须携带明确的 **`User-Agent`** 请求头（如 `RH-Vibex-T8-AutoMatic/1.0`）；Python 标准库默认 `Python-urllib/3.x` 会触发网关入口拦截（HTTP 403 / `error code: 1010`，不扣费）。

---

## 一、`suno-generation`（Suno v6）核心接口

### 1. 提交生成任务
- **Endpoint**：`POST https://api.seedance.nz/v1/music/generations`
- **计费 SKU**：`suno-generation`（按上游实际消耗结算，失败全额退款；通常单次生成返回 **2 轨**独立候选 MP3）
- **实测可用版本（`allowed_versions`）**：`v6`（推荐最新旗舰）、`v6-wild`、`v6-mini`、`v5.5`、`v5`、`v4.5-all`、`v4.5+`、`v4.5`、`v4`、`v3.5`

| 字段 | 类型 | 必填 | 说明 |
| :--- | :--- | :---: | :--- |
| `model` | string | 否 | 固定写 `"suno"`（不参与路由，由路径推导 SKU） |
| `version` | string | **是** | 推荐 `"v6"`（也支持 `"v6-wild"` / `"v6-mini"` / `"v5.5"`） |
| `custom` | bool | 否 | `true` 自定义曲名/风格/结构歌词；`false` 简单灵感模式 |
| `instrumental` | bool | 否 | `true` 纯伴奏/配乐；`false` 带人声演唱 |
| `title` | string | 否 | 曲名（`custom=true` 时推荐填写） |
| `style` | string | 否 | 风格、配器、BPM、情绪、母带质感标签 |
| `prompt` | string | **是** | 歌词或段落结构指令（如 `[Intro] / [Build-up] / [Drop] / [Climax] / [Outro]`） |
| `vocal_gender` | string | 否 | 人声偏好（带演唱时可选） |

**请求示例（Suno v6 定制史诗混剪配乐）**：
```json
{
  "model": "suno",
  "version": "v6",
  "custom": true,
  "instrumental": true,
  "title": "2027 AI Spring Festival Gala Trailer",
  "style": "epic chinese orchestral hybrid trap, guzheng, suona, taiko war drums, cinematic brass, cyber electronic bass drop, festive celebratory anthem, 132 bpm, studio master, instrumental",
  "prompt": "[Intro - 0:00 to 0:12]\nMysterious solo guzheng plucks with deep cinematic braaam, rising tension percussion.\n\n[Drop 1 - 0:12 to 0:50]\nMassive festive orchestral-electronic drop, pounding Chinese war drums, soaring erhu and cyber synth lead.\n\n[Breakdown - 0:50 to 1:15]\nPlayful rhythmic pizzicato and snappy beat for comedy cuts.\n\n[Final Climax Drop 2 - 1:15 to 2:10]\nExplosive celebratory climax with full orchestra, suona fanfare, fireworks energy.\n\n[Outro - 2:10 to 2:30]\nTriumpant final gong and orchestral chord resolve."
}
```

**提交响应**：
```json
{
  "code": 200,
  "data": [
    {
      "status": "submitted",
      "task_id": "task_xxxxxxxxxxxx"
    }
  ]
}
```

### 2. 轮询任务并下载双轨 MP3
- **Endpoint**：`GET https://api.seedance.nz/v1/music/tasks/{task_id}`（每 5 秒轮询，直至 `data.status` 为 `"completed"` 或 `"failed"`）
- 完成后从 `data.result.music[]` 取出 `audio_url`、`duration`、`title` 并**立即下载转存本地**。

---

## 二、二次处理 Actions（31+ 扩展能力）

基于已生成的 `task_id` + `audio_index`（1-based，第 1 轨或第 2 轨），还可调用 `POST /v1/music/generations/{action}`：
- **创作延展**：`extend`（`continue_at` 续写）、`upload-cover`（翻唱改编，默认 `v6`）、`upload-extend`（外部音频续写，默认 `v6`）、`mashup`（双轨混音）、`create-model`（6–24 段参考建专属音乐模型）
- **后期精修**：`stems` / `stems-all`（分轨提取人声/鼓/贝斯/乐器）、`wav`（无损 WAV 导出）、`remaster`（母带重制）、`bpm`（节拍检测）、`aligned-lyrics`（逐字对齐歌词）、`crop` / `fade-in` / `fade-out` / `replace-music` / `adjust-speed`

---

## 三、内置一键脚本（零硬编码密钥）

使用本 Skill 内置的 [scripts/suno_v6_generate.py](../scripts/suno_v6_generate.py) 直接生成、轮询、下载并自动分析 BPM / Drop / 节拍点：

```bash
# 先在当前终端设置环境变量（严禁写入 Git 仓库）
# PowerShell: $env:SEEDANCE_API_KEY = "YOUR_SEEDANCE_API_KEY"
# Bash:       export SEEDANCE_API_KEY="YOUR_SEEDANCE_API_KEY"

python "<SKILL_DIR>/scripts/suno_v6_generate.py" \
  --title "2027 Gala Epic Trailer" \
  --style "epic chinese orchestral hybrid electronic, guzheng, war drums, 132 bpm, festive climax, instrumental" \
  --prompt-file "./trailer_suno_prompt.txt" \
  --version v6 \
  --instrumental \
  --out-dir "./music" \
  --analyze
```
