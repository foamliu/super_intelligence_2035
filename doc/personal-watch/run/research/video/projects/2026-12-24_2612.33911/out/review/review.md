# 自审报告 · arXiv:2612.33911（KiroLean）

## 1. ffprobe
- 容器：MP4 · 时长 **155.56s** · 大小 **8,072,243 B（8.07 MB）** · bit_rate 415,121
- 视频：h264 · High · **1920×1080** · **30fps** · yuv420p
- 音频：aac · 44.1kHz · stereo · 192k
- MD5：`814fd9b260989bdd8f24f75c5aa2bf28`

## 2. volumedetect
```
mean_volume: -19.4 dB
max_volume:  -1.5 dB
```

## 3. 画面抽查（contact sheet）
![contact](contact_sheet.jpg)

- 抽帧点（按时间顺序）：7.4 / 22.1 / 36.9 / 51.6 / 66.3 / 81.1 / 95.8 / 110.6 / 125.3 / 140.1 / 154.8 s
- 全部为自绘 Canvas 场景 + 底部中文字幕（Noto Sans CJK SC，白字黑描边）；未使用论文原图。
- blackdetect：仅 58.30–58.67s 一处（0.37s，场景 2→3 转场背景帧），属转场，非黑帧事故。

## 4. 交付物清单
- OK  成片 `research/video/out/2026-12-24_2612.33911.mp4`（`.gitignore` 的 `*.mp4` 不入 git；≤20MB）
- OK  `out/subs.srt` / `out/subs.ass`（字幕）
- OK  `out/timings.json`（时间轴，155.564s）
- OK  `out/review/contact_sheet.jpg` + `out/review/review.md`
- OK  `spec.py` + `web/*.js`（自绘 Canvas 工程）
- OK  口播稿 `research/video/scripts/2612.33911.md`

## 5. 已知说明
- 画面为自绘 Canvas 动画，未使用论文原图；数字均出自论文摘要/正文/表格（作者自报，未复现）。
- 音频：edge-tts（zh-CN-XiaoxiaoNeural）+ 环境铺底和声（合成 pad），loudnorm I=-16:TP=-1.5。
- 字幕烧录：libass（PlayRes 1920×1080 / 52px / Outline 3 / MarginV 64）。
- 渲染记录：首次 08:59 在 280/4667 帧中断（TargetCloseError）；12:06 从 280 帧续渲至 4667 帧（`/tmp/opencode/vidbuild_r517/render_cont.log`，exit=0），12:38 ffmpeg 合成。
