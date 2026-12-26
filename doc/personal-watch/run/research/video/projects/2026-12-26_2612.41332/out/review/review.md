# 自审报告 · arXiv:2612.41332（CADFlow）

## 1. ffprobe
- 容器：MP4 · 时长 **179.66s** · 大小 **9,136,476 B（9.14 MB）** · bit_rate 406,834
- 视频：h264 · High · **1920×1080** · **30fps** · yuv420p
- 音频：aac · 44.1kHz · stereo · 192k
- MD5：`75ff136cf14922b0a3ff193f33883329`

## 2. volumedetect
```
mean_volume: -19.2 dB
max_volume:  -1.7 dB
```

## 3. 画面抽查（contact sheet）
![contact](contact_sheet.jpg)

- 抽帧点（按时间顺序）：7.4 / 22.1 / 36.9 / 51.6 / 66.3 / 81.1 / 95.8 / 110.6 / 125.3 / 140.1 / 154.8 / 169.5 s
- 全部为自绘 Canvas 场景 + 底部中文字幕（Noto Sans CJK SC，白字黑描边）；未使用论文原图。
- blackdetect：仅场景转场背景帧（29.97–30.27 / 67.20–67.47 / 99.30–99.57 / 141.47–141.73s，各 0.27–0.30s）与片尾 179.47–179.60s，属转场/收尾，非黑帧事故。

## 4. 交付物清单
- OK  成片 `research/video/out/2026-12-26_2612.41332.mp4`（`.gitignore` 的 `*.mp4` 不入 git；≤20MB）
- OK  `out/subs.srt` / `out/subs.ass`（字幕）
- OK  `out/timings.json`（时间轴，179.660s）
- OK  `out/review/contact_sheet.jpg` + `out/review/review.md`
- OK  `spec.py` + `web/*.js`（自绘 Canvas 工程）
- OK  口播稿 `research/video/scripts/2612.41332.md`

## 5. 已知说明
- 画面为自绘 Canvas 动画，未使用论文原图；数字均出自论文摘要/正文/表格（作者自报，未复现）。
- 音频：edge-tts（zh-CN-XiaoxiaoNeural）+ 环境铺底和声（合成 pad），loudnorm I=-16:TP=-1.5。
- 字幕烧录：libass（PlayRes 1920×1080 / 52px / Outline 3 / MarginV 64）。
- 渲染记录：r574 18:00 时窗用 2 个 detached worker 分半渲染 5390 帧（0–2700 / 2700–5390，均 exit=0，18:52 完成）→ ffmpeg 合成（`/tmp/opencode/vidbuild_r574/final.mp4`）。
- 发布状态：已成片交付；头条发布待执行（未伪造头条链接）。
