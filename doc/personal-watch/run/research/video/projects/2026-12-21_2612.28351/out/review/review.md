# 自审报告 · arXiv:2612.28351

## 1. ffprobe
- 容器：MP4 · 时长 **155.87s** · 大小 **9,357,318 B（9.36 MB）** · bit_rate 480,272
- 视频：h264 · **1920×1080** · **30fps** · yuv420p
- 音频：aac · 44.1kHz · stereo · 192k
- MD5：`888a0903d70afd59065ba6a895dd291f`

## 2. volumedetect
```
mean_volume: -19.7 dB
max_volume:  -1.8 dB
n_samples:  13744128
```

## 3. 画面抽查（contact sheet）
![contact](contact_sheet.jpg)

- 抽帧点：7.4 / 22.1 / 36.9 / 51.6 / 66.3 / 81.1 / 95.8 / 110.6 / 125.3 / 140.1 / 154.8 s
- 全部为自绘 Canvas 场景 + 底部中文字幕（Noto Sans CJK SC，白字黑描边）；无论文原图。
- blackdetect：仅场景切换淡出的背景色帧（22.3–22.5、50.0–50.3、91.8–92.0、123.1–123.9 s，≤0.4s），属转场，非黑帧事故。

## 4. 交付物清单
- OK  `out/2026-12-21_2612.28351.mp4`（本次成片，位于 `research/video/out/`；`.gitignore` 的 `*.mp4` 不入 git）
- OK  `out/subs.srt`（73 条字幕）
- OK  `out/timings.json`（时间轴）
- OK  `out/review/contact_sheet.jpg`
- OK  `spec.py` + `web/*.js`（自绘 Canvas 工程）

## 5. 已知说明
- 画面为自绘 Canvas 动画，未使用论文原图；数字均出自论文摘要/正文/表格（作者自报，未复现）。
- 音频：edge-tts（zh-CN-XiaoxiaoNeural）+ 环境铺底和声（合成 pad），loudnorm I=-16:TP=-1.5。
- 字幕烧录：libass（PlayRes 1920×1080 / 52px / Outline 3 / MarginV 64）。
