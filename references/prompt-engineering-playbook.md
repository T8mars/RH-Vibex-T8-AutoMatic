# 多模态提示词与素材实战避坑手册（视频 / 生图 / 音频通用）

> By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

以下规则来自 50+ 条成片实战验收总结，适用于 **VibeX（Wan 3.0 / Seedance 2.5 / GPT-2.6 / Qwen-Image-3 / 音频工作台）** 及 **真真 AI（ZZAI）** 主流视频、图像与音频模型，显著提升首出通过率、省积分：

---

## 1. 参考图准备规范
1. **单人干净主体，零干扰人物/文字**：参考图里若带第二个人、字幕、话筒 logo 或复杂 UI，模型极易把干扰元素带进输出。务必先裁剪为干净单人正面近景，并用 `qc_contact_sheet.py` 生成 Contact Sheet 肉眼过检后再批量进 `资产库`。
2. **服装参考必须「无头无脸」三视图**：多图参考换装时，`@图片2`（服装三视图）严禁带模特头脸或头发，只留隐形人台/服装轮廓，否则会与 `@图片1` 的人脸 ID 抢权导致换脸漂移。
3. **锁定画面比例**：若走单图参考且不经网页比例选择器（如直接调 API），竖屏肖像图会导致输出变竖屏；提前把单人照居中放到 `1280×720`（`16:9`）中性深色画布上即可强制输出标准横屏。

## 2. 真人口播防僵硬 & 防「开头变旁白」
1. **去肌肉化·自然活人感**：
   - 只锁「五官长相、脸型轮廓与发型保持与 `@图片1` 一致」，**严禁写「神态与 `@图片1` 100% 一致」**（会导致脸部僵死）。
   - 禁用套话：`晚会/播音腔主持人口播`、`大方优雅`、`温暖明媚的笑容`、`口型精准同步`（会诱发过度用力咧嘴和面部肌肉紧绷）。
   - 必加松弛词：`面部肌肉完全放松、微表情克制，像 UP 主平时面对面和朋友轻松聊天一样开口，嘴唇开合轻柔自然`。
2. **防开头变画外音旁白**：
   - 切忌在开头写长达 3 秒的「背身 / 仰望天空 / 闭嘴静默动作」，否则 Wan 3.0 会在第 0–1 秒提前起声，导致前几秒变成没有口型的旁白。
   - **正确写法**：第 `0 秒`起即正面面向镜头，动作精简到 `0–1.5 秒` 内与开口自然衔接，并显式注明「全程为画面人物本人亲口对着镜头说话，严禁任何画外音或旁白」。

## 3. 中文口播发音防误读（无内嵌字幕场景）
- 遇到模型反复误读的字词（例如「像素幻想」容易被吞音/误读为「降速幻想」）：
  1. 在口播引号内改写为**无歧义标准同音字**（如 `象素幻想`），在无内嵌字幕场景下观众只听声音，发音 100% 准确；
  2. 去掉台词中多余的 `《》` 书名号，在容易黏连的专有名词前加一个逗号制造自然停顿；
  3. **不要**在引号之外再次重复引用该专有名词（容易干扰音频编码器）；
  4. 返工生成后，先用 `ffmpeg -i video.mp4 -vn audio.mp3` 抽音轨听检通过，再决定是否超分，避免浪费超分费用。

## 4. 审核合规与安全提速
- 严禁在提示词中写入受版权保护的动漫角色原名或作品 IP 名；只客观描述服装材质、剪裁、配色和安全道具。
- 涉及真人参考图时，务必在 VibeX 勾选 **`宽审核`**（或 `Flux3` 调高 `审核容忍度`、音频切 `海外宽审 Dola`），显著降低误拦截概率。

## 5. 纯动作 / 反应镜头模板（显式禁声，避免违和 AI 声）
- 当只需要人物自然反应镜头（如观众鼓掌、微笑点赞、工作专注、产品互动）时，**显式禁止人物开口说话**，既保留最高人脸还原度，又彻底避免 AI 合成不贴本人原声的尴尬。以下以剧场观众席反应镜头为例：
  ```text
  昏暗大气的黑色垂幕大剧场观众席实拍中近景，前侧方观众抓拍视角，16:9 横屏电影级自然浅景深。
  背景是深邃黑色大礼堂垂幕与排排红色天鹅绒座椅，周围坐满面带笑容、热烈鼓掌的虚化观众群，
  温暖明亮的舞台反射光洒在人物脸上。画面前景主位坐着与 @图片1 中五官长相、脸型轮廓与发型完全一致的人物。
  0到6秒，他先微笑着望向前方舞台，随即开心地双手热烈鼓掌，频频点头并向舞台竖起大拇指点赞。
  全程只专注微笑鼓掌与自然赞许动作，人物本人全程闭口微笑或开心大笑、绝不开口说话（无个人台词、无独白配音），
  音频仅为台下全场观众此起彼伏的热烈掌声与欢呼声，真实自然肤质与光影，无字幕无水印。
  ```

---

## 6. 英文视频提示词等效模板（适用于海外模型 / 真真 AI 英文模型）
- **自然松弛口播（反肌肉紧绷 + 0 秒防旁白）**：
  ```text
  Medium close-up of the person from @image1, preserving facial features, jawline, and hairstyle naturally.
  Relaxed facial muscles, subtle natural micro-expressions, speaking casually to the camera as if chatting with a close friend—no stiff broadcast smile or exaggerated jaw movement.
  From 0.0s the subject faces the camera directly and begins speaking on-camera immediately (strictly direct on-camera speech, NO off-screen voiceover or narration). Natural skin texture, cinematic lighting, no subtitles, no watermark.
  ```
- **纯反应无台词镜头（Silent Reaction Shot）**：
  ```text
  Candid medium close-up of the person from @image1 reacting warmly: smiling, nodding, and applauding enthusiastically for 6 seconds.
  The subject keeps their mouth closed or laughs silently—strictly NO spoken dialogue, NO individual voice, and NO voiceover. Ambient background applause and room tone only.
  ```

## 7. 生图与图层分解提示词技巧（`图像编辑` / 真真 AI 生图）
1. **中文海报文字（`Qwen-Image-3 / Pro`）**：把精确中文标题用双引号包裹并指定版式位置（例如：`海报顶部居中粗体白字显示"2027 开源盛典"，底部小字显示"北京 · 现场直播"`），同时一次开 `出图数量 4` 挑最优版面。
2. **透明底贴纸 / Logo / 图标（`GPT-2.6 Sunburst/Flare`）**：设置 `背景: 透明` + `格式: PNG`（矢量图标可选 `SVG`），提示词明确写 `clean isolated subject centered with generous margin, crisp silhouette, no drop shadow clipped at edges, pure transparent background`。
3. **方便拆层的设计稿（`Seedream 5.5 图层分解`）**：先生成前景、主体、文字、背景层次分明且无过度重叠融合的原图，再切 `能力模式: 图层分解` 并按需勾选 `识别图层文字`，即可拆出可编辑独立图层。

## 8. 音频工作台提示词与素材技巧（`音频生成` / `视频翻配` / `音频分轨`）
1. **音色克隆参考音频**：提供 `5–15 秒` 干净干声（无背景音乐、无混响、无多人重叠说话、采样率 `44100/48000 Hz`），效果远好于嘈杂长录音。
2. **多语种 `视频翻配`（30 国语言）**：若原视频含专业术语或快语速对白，建议开启 `对白增强（中/高）` 并附带精确时间轴的 `.srt` 字幕文件，翻配口型与节奏对齐度显著更高。
3. **`音频分轨`（最多 6 轨）**：在 `分轨说明` 中用清晰短语逐轨列明目标声源（如 `轨1：主唱人声；轨2：纯伴奏音乐；轨3：现场掌声与环境音效`），避免含糊描述。
