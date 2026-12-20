# 自审报告 · arXiv:2612.29384

## 1. ffprobe
```json
{
 "programs": [],
 "stream_groups": [],
 "streams": [
  {
   "index": 0,
   "codec_name": "h264",
   "codec_type": "video",
   "width": 1920,
   "height": 1080,
   "r_frame_rate": "30/1"
  },
  {
   "index": 1,
   "codec_name": "aac",
   "codec_type": "audio",
   "sample_rate": "44100",
   "channels": 2,
   "r_frame_rate": "0/0"
  }
 ],
 "format": {
  "duration": "176.900000",
  "size": "13181129",
  "bit_rate": "596094"
 }
}
```

## 2. volumedetect
```
[Parsed_volumedetect_0 @ 0x55aea26a3780] n_samples: 0
[Parsed_volumedetect_0 @ 0x7f97d0001a40] n_samples: 15603712
[Parsed_volumedetect_0 @ 0x7f97d0001a40] mean_volume: -18.3 dB
[Parsed_volumedetect_0 @ 0x7f97d0001a40] max_volume: -2.0 dB
[Parsed_volumedetect_0 @ 0x7f97d0001a40] histogram_1db: 2
[Parsed_volumedetect_0 @ 0x7f97d0001a40] histogram_2db: 105
[Parsed_volumedetect_0 @ 0x7f97d0001a40] histogram_3db: 527
[Parsed_volumedetect_0 @ 0x7f97d0001a40] histogram_4db: 2292
[Parsed_volumedetect_0 @ 0x7f97d0001a40] histogram_5db: 8452
[Parsed_volumedetect_0 @ 0x7f97d0001a40] histogram_6db: 20719
```

## 3. contact sheet
![contact](contact_sheet.jpg)

## 4. 亮度抽样（meanRGB）

| t(s) | mean lum | min | max |
|--:|--:|--:|--:|
| 7.4 | 20.7 | 7 | 119 |
| 22.1 | 19.6 | 7 | 116 |
| 36.9 | 19.7 | 7 | 176 |
| 51.6 | 18.3 | 7 | 150 |
| 66.3 | 21.5 | 7 | 151 |
| 81.1 | 19.2 | 7 | 141 |
| 95.8 | 18.1 | 7 | 152 |
| 110.6 | 19.5 | 7 | 151 |
| 125.3 | 19.7 | 7 | 147 |
| 140.1 | 21.7 | 7 | 149 |
| 154.8 | 21.0 | 7 | 151 |
| 169.5 | 20.9 | 7 | 117 |

- 疑似黑帧时间点: 无

## 5. 交付物清单

- OK  final.mp4  (12872 KB)
- OK  video_only.mp4  (7575 KB)
- OK  video_audio.mp4  (11907 KB)
- OK  music.wav  (30646 KB)
- OK  subs.srt  (4 KB)
- OK  timings.json  (3 KB)

## 6. 已知说明

- 画面为自绘 Canvas 动画，未使用论文原图；数字均出自论文摘要/正文（作者自报，未复现）。
- 示意图（非实测数据）已在片中标注「示意」。
- 音频：TTS edge-tts + mido/FluidSynth BGM，loudnorm I=-16:TP=-1.5。
