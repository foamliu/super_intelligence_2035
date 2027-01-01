---
name: paper2video
description: 把一篇论文（arXiv）做成 2–3 分钟中文科普视频：3Blue1Brown 风格的
  Canvas 代码动画 + 逐句 TTS 配音 + MIDI 配乐 + 中文字幕，附自审与头条视频发布口径。
  当用户说「把这篇论文做成视频」「做个两分钟论文视频」「paper2video」「每天转一个视频」
  「发头条视频」时使用。覆盖：选题、口播文案、时间轴、Canvas 动画图元、工具链体检、
  逐帧渲染、合成烧字幕、自审判据、头条视频上传（简介带 xianlun 论文链接）。
---

# paper2video — 论文 → 2–3 分钟科普视频（代码驱动）

> **用途**：research 线「目的 2（科普视频 → 涨粉）」的执行手册。
> **片长口径（用户令 2026-12-20）**：**2–3 分钟即可，不必严格 120 秒**（脚本默认 `TARGET_MIN=120 / TARGET_MAX=180`，自动配平）。
> **首个成片**：`research/video/out/2026-12-20_2612.26095.mp4`（119.8s · 1920×1080 · 30fps），
> 完整参考实现见 `examples/2612_26095/`。

---

## 0. 产出与验收（完成定义）

| 产物 | 位置 | 验收 |
|:--|:--|:--|
| 成片 | `research/video/out/<YYYY-MM-DD>_<arXiv>.mp4` | 1920×1080 / 30fps / H.264+AAC 44.1k / **120–180s** / ≤20MB / 音量无削波（max ≤ −0.5dB） |
| 口播稿 | `research/video/scripts/<arXiv>.md` | 含论文原题 / 作者 / arXiv 链接 / 分镜提示 / 「论文解读」标注 |
| 台账 | `research/video/out/MANIFEST.md` | 加 1 行：日期 / arXiv / 时长 / 大小 / MD5 / 头条链接 / 状态 |
| 自审 | `<project>/out/review/review.md` | ffprobe + volumedetect + contact sheet + 亮度抽样，**无黑帧** |
| 头条视频 | `mp.toutiao.com` 视频发布 | 标题 + **简介带 xianlun 链接** + 话题；发布证据记台账 |

**上传头条视频**：见 §9（入口 / 简介链接 / 降级写法 / 铁律）。

---

## 1. 铁律（违反任何一条 = 返工）

| # | 铁律 | 说明 |
|:--:|:--|:--|
| 1 | 🚫 不盗用论文原图 | 画面**全部自绘**（Canvas 几何图形）；示意图标注「示意」 |
| 2 | 🚫 不夸大 / 不编数 | 每个数字可追到论文摘要/正文（写清是作者自报、未复现）；负结果照写 |
| 3 | ✅ 明标「论文解读」 | 片头角标 + 片尾「论文解读 · 非官方 · 非结论 · 画面均为自绘」+ arXiv 号 |
| 4 | ✅ 必须给链接 | 片尾写 arXiv 链接；**头条视频简介带 xianlun 中文版链接** `http://xianlun.cn/abs/<arXiv>` |
| 5 | 📦 大文件不入 git | 成片 ≤20MB 可入库（`git add -f` 绕过 `*.mp4` 忽略）；>20MB 走外链 + `MANIFEST.md` 记路径 |
| 6 | ⏱ 每天 1 条 | 每日一轮做 1 条完整成片并上传；停/调频只认用户令 |
| 7 | 🚫 凭证不入库 | 头条登录态走 Chrome CDP（9222），不写 cookie / 密码进仓库 |

---

## 2. 目录结构（skill ↔ 项目）

```
run/skills/paper2video/          ← 本 skill（公用，长期不动）
├─ SKILL.md
├─ scripts/
│  ├─ env_check.py               ← 工具链体检（开工前先跑）
│  ├─ new_project.py             ← 新建项目骨架
│  ├─ spec_template.py           ← spec.py 模板
│  ├─ spec_loader.py             ← 读 spec.py
│  ├─ 01_tts.py  02_make_midi.py  03_assemble.py  04_review.py  run_all.py
├─ web/                          ← 公用动画引擎（不用改）
│  ├─ lib.js  lib2.js  main.js  index.html  record.mjs
└─ examples/2612_26095/          ← ★ 完整可跑参考（spec.py + web/scene1..5.js）

run/research/video/projects/<YYYY-MM-DD>_<arXiv>/   ← 每期一个项目（建在 research 侧）
├─ spec.py                       ← 文案 + 论文元信息（唯一「内容」文件之一）
├─ web/                          ← 引擎拷贝 + 本期的 scene1..5.js（要重写）
└─ out/                          ← frames/ tts/ music.wav final.mp4 review/ …
```

**公用引擎不要改**：`lib.js`（图元）、`lib2.js`（背景/页眉/eventTable/miniClockMap）、`main.js`（场景切换+淡入淡出）、`record.mjs`（逐帧录制）。

---

## 3. 五步流程

```bash
# 0) 体检（缺什么装什么；见 §10）
python3 run/skills/paper2video/scripts/env_check.py

# 1) 建项目骨架
python3 run/skills/paper2video/scripts/new_project.py \
        --dest run/research/video/projects/2026-12-21_2612.XXXXX --arxiv 2612.XXXXX --date 2026-12-21
#    然后把 examples/2612_26095/web/scene*.js 拷进 <项目的>/web/ 再改（最快）
#    在 <项目的>/web 里装依赖：npm init -y && npm i puppeteer-core --no-audit --no-fund

# 2) 写文案 → spec.py 的 SCENES；写画面 → web/scene1..5.js

# 3) 一键跑（① TTS+时间轴 ② 逐帧 ③ 配乐 ④ 合成烧字幕 ⑤ 自审）
python3 run/skills/paper2video/scripts/run_all.py --project run/research/video/projects/2026-12-21_2612.XXXXX
#    只重合成： --skip-tts --skip-render --skip-music
```

**分步说明**

| 步 | 脚本 | 干什么 | 产物 |
|:--:|:--|:--|:--|
| ① | `01_tts.py` | edge-tts 逐句合成 → ffprobe 实测时长 → 自动配平到场长区间 → 写时间轴 | `out/tts/*.mp3`、`out/timings.json`、`web/timings.js`、`out/subs.srt` |
| ② | `web/record.mjs` | puppeteer + Chrome 逐帧 `setTime(t)` 截图 | `out/frames/f_00001.png…` |
| ③ | `02_make_midi.py` + FluidSynth | Am–F–C–G 轻钢琴+Pad+贝斯 84BPM | `out/music.mid` → `out/music.wav` |
| ④ | `03_assemble.py` | 帧→mp4；逐句旁白 adelay + 配乐 → loudnorm → 烧字幕 | `out/final.mp4` |
| ⑤ | `04_review.py` | ffprobe / volumedetect / 12 帧 contact sheet / 亮度抽样 | `out/review/review.md` |

> **渲染慢时**：`node record.mjs --out ../out/frames --fps 30 --from 0 --to 900` 可分段；
> 4 个进程并行（如 0-900 / 900-1800 / 1800-2700 / 2700-3594）≈ 4 分钟渲完 120s@30fps（1080p）。
> 改了画面重渲：只重渲受影响段落 + `run_all.py --skip-tts --skip-render --skip-music` 重合成。

---

## 4. 口播文案规范（2–3 分钟）

| 片长 | 汉字数 | 句数 | 备注 |
|:--|:--|:--|:--|
| 120s | ≈ 380–440 | 12–16 | 实测：424 字 → 119.8s（XiaoxiaoNeural, +0%） |
| 150s | ≈ 480–540 | 14–20 | 推荐落点（最稳） |
| 180s | ≈ 580–650 | 16–22 | 上限 |

**五段结构**（写进 `spec.py` 的 `SCENES`，label 带编号）：

1. **钩子（0–12s）**：一个反直觉事实 / 一个数字 / 一个问题。别铺垫。
2. **问题（15–35s）**：为什么难；以前怎么做；缺什么。
3. **方法（35–100s）**：核心想法（**一个比喻 + 一个图示**）+ 关键步骤 / 关键数字。
4. **结果（100–130s）**：数字 + 对照/反直觉结论。
5. **意义 + 片尾（最后 15s）**：意义/局限（负结果照写）+「这是一期论文解读，链接在简介」。

**写法要点**

- 一句 ≤ 30 字（TTS 单句 ≤ 8s，字幕好切）；口语，短句；不用「首先/其次/综上所述」。
- 数字写成中文读法：`百分之五十七点九`、`一万七千多道题`；符号只在**画面**出现。
- 英文术语先说中文（「双时钟表示」），再说缩写（DTR）；不要念整段英文。
- **每个数字必须在 `research/video/scripts/<arXiv>.md` 的「复现/核验清单」里对应一句摘要原文**（作者自报、未复现）。
- 修改文案后：**删掉该句 `out/tts/<id>.mp3` 或 `01_tts.py --force`**，否则会沿用旧音频的旧时长。

---

## 5. 时间轴机制（动画与字幕同源）

`out/timings.json`（由 `01_tts.py` 生成）：

```json
{ "total": 149.6,
  "scenes": { "s1": {"start":2.0,"end":19.4,"label":"01 · 钩子"}, ... },
  "lines": [ {"id":"l1_1","start":2.4,"end":8.1,"scene":"s1"}, ... ] }
```

- `web/timings.js` 是同一份数据的 `window.TIMINGS`，`lib.js` 里 `L('l2_3')` 取出该句 `{start,end}`。
- **动画只用相对锚点**：`L('l3_2').start + 0.5`，不要写死秒数 → 改文案后画面自动跟上。
- 配平规则（`01_tts.py::fit_timeline`）：自然时长 < 120s → 先加片尾（≤+2.5s）再摊到场景间隔；
  > 180s → 逐轮压停顿（句间 ≥0.18 / 场景 ≥0.45 / 片尾 ≥1.0）；仍超会打印 `[WARN]`（精简文案或 `RATE="+4%"`）。
- 场景边界：`main.js` 取相邻场景的**中点**做 0.26s 淡入淡出（避免两场景窗口重叠导致黑屏——这是本期踩过的坑）。

---

## 6. 动画写法（3Blue1Brown 风）

**画布** 1920×1080；**安全区**：内容 y∈[110, 850]；**y>880 是字幕区**（后烧，别放关键内容）。
左上 88,74 有场景章号（`drawHeader` 自动画），右上自动画「论文解读 · arXiv:xxxx」。

**配色（`C` 对象）**

| 变量 | 色值 | 语义（示例，每期可重定义但要写进画面） |
|:--|:--|:--|
| `blue` | `#58C4DD` | 概念 A（本期=屏幕时间） |
| `green` | `#83C167` | 概念 B（本期=世界时间） |
| `yellow` / `orange` / `red` / `purple` | `#F2D35A` / `#F0AC5F` / `#FC6255` / `#B18CE0` | 强调 / 对照 / 错误 / 第三类 |
| `ink` / `muted` / `dim` | `#e9eef6` / `#8b97ab` / `#5a6678` | 正文 / 次要 / 弱 |

**字体**：中文 `Microsoft YaHei`（Linux 回退 `Noto Sans CJK SC`）；数学 `Cambria Math`（回退 `Times New Roman` 斜体）。

**图元（`lib.js` / `lib2.js`，全部是 `t` 驱动的纯函数）**

```js
text(str, x, y, {size, color, align, weight, ls, alpha})     // 文字（带 alpha）
mathLine([{s:'t',math:true,color},{s:' = '},...], cx, y, {size, alpha})   // 数学混排
tLabel(x, y, 'screen'|'world', color, {size})                 // 斜体 t + 下标
panel(x, y, w, h, {r, fill, stroke, alpha})                  // 圆角面板
chip(label, x, y, color, {size, alpha})                      // 胶囊标签（返回宽度）
axis(x0, x1, y, color, {ticks, lw, alpha})                   // 带刻度时间轴
ribbon(xT0, xT1, yT, xB0, xB1, yB, color, {alpha})           // 映射带（上区间→下区间）
arrow(x0,y0,x1,y1,{color,lw,head,alpha}) ; seg(...) ; dot(x,y,r,color,{glow,alpha})
check(x,y,s,color) ; cross(x,y,s,color) ; checkBadge(cx,cy,r,color,{alpha})
eventTable(x, y, w, {rows, rowAlpha, headA, alpha})          // 事件表（返回列坐标/rowY(i)）
miniClockMap(x0, x1, yT, yB, [{t0,t1,w0,w1,color}], {alpha})  // 双轴 + 映射带
```

**缓动**：`prog(t,t0,t1)` 0→1 线性；`ease/easeOut/easeIn`；`win(t,a,b,c,d)` = 淡入 a..b · 保持 · 淡出 c..d。

**场景骨架（每期重写 5 个 `scene_sN(t)`）**

```js
function scene_s1(t) {
  const s = SC.s1, l1 = L('l1_1').start, l2 = L('l1_2').start;
  const aIn = ease(prog(t, s.start + 0.15, s.start + 0.85));
  panel(400, 130, 1120, 390, { r: 24, alpha: aIn });
  text('核心概念', 960, 200, { size: 44, align: 'center', alpha: aIn * ease(prog(t, l1, l1 + 0.5)) });
  // 逐元素入场：都用 ease(prog(t, 锚点, 锚点 + 0.5)) 乘到 alpha 上
  // 数字滚动： const v = Math.round(target * easeOut(prog(t, ts, ts + 1.0)));
}
```

**画面语汇（挑 3–4 种就够一部片）**：两条轴 + 映射带（表达「映射/对照」）；并排卡片（表达「三种情况/三种方法」）；
事件表逐行填入（表达「结构化输出」）；刻度尺 + 区间条（表达「区间/范围」）；数轴上的负/正区间（表达「涨跌」）；数字滚动卡片（表达「规模」）。

**常见坑**：文字压到轴线上（留 20px）；两段文字 x 重叠（用 `measureText` 或预留）；忘记乘 `alpha`（元素不淡出）；
同时画两个场景（用 `L()/SC` 的 `start/end` 判断 phase 的 `win`）。

---

## 7. 音频与字幕

- **旁白**：`edge-tts`（`zh-CN-XiaoxiaoNeural`，可换 `zh-CN-YunxiNeural` 男声）。**逐句**合成 → 用实测时长排时间轴。
  edge-tts 需联网（服务器有代理时：`export HTTPS_PROXY=http://127.0.0.1:7897` 后再跑）。
- **配乐**：`02_make_midi.py`（mido，Am–F–C–G，84 BPM，弦乐 pad + 钢琴分解 + 贝斯）→ FluidSynth（`-g 0.7 -r 44100`）。
  `03_assemble.py --music-volume 0.42`（实测：比人声低约 13 dB；0.16 太弱 → 人声 alone 像干念）。
- **混音**：每句 `adelay=<start>` → `amix normalize=0` → `atrim=total` → `loudnorm=I=-16:TP=-1.5:LRA=11` → `-ar 44100 -b:a 192k`。
- **字幕**：`out/subs.srt`（**≤20 字/条、整句优先、不跨分句**），libass 烧录：
  `FontName=Microsoft YaHei, FontSize=16, Outline=1.4, Shadow=0.5, MarginV=26`（1080p 下字高 ≈45px，实测 y=933–976）。
  `subtitles=` 用**相对路径 + cwd=out**（避免 Windows 路径转义坑）。

---

## 8. 自审判据（`04_review.py` → `out/review/review.md`）

- [ ] ffprobe：1920×1080、30fps、h264、aac 44100 2ch、时长落在 **120–180s**
- [ ] volumedetect：`max_volume ≤ -0.5 dB`（无削波）；`mean_volume` −17 ~ −21 dB 之间
- [ ] 抽查窗口音量：片头（纯配乐）≈ −32 dB；讲话段 ≈ −19 dB（配乐比人声低 12–14 dB）
- [ ] 12 帧 contact sheet 看过：无黑帧、无文字重叠、无越界（亮度抽样 mean ≥ 6）
- [ ] 字幕在画：`final` 字幕带（y 864–1080）有白字、`video_only` 同区域为空
- [ ] 本机 ComfyUI 在线时可选加固：`qwen3_asr` 听旁白、`sound_caption` 听配乐（离线则记 infra，不阻断）

---

## 9. 上传头条视频（简介必须带 xianlun 链接）

**前置检查（发前必过）**

1. `curl -s -o /dev/null -w "%{http_code}" http://xianlun.cn/abs/<arXiv>v1` → **200**（= 该论文中文版已在站上）。
   不是 200 → **先按 `xianlun-paper-translate-upload` skill 译传**；当天来不及 → 换一篇已译传的做视频。
2. Chrome CDP 自检：`curl -s http://127.0.0.1:9222/json/version`（news 线已登录头条账号；不写 cookie 进仓库）。

**发布要素**

| 项 | 口径 |
|:--|:--|
| 入口 | `mp.toutiao.com` → 视频发布（上传本地 mp4） |
| 标题 | ≤ 30 字，钩子式，**不夸大**（禁「颠覆/革命/突破性」除非论文原文有） |
| 简介 | 2–4 句说清「论文解决什么问题 / 一句话结论 / 为什么值得看」；**文末带先论文链接**：`http://xianlun.cn/abs/<arXiv>`（纯文本） |
| 链接降级 | 被拦 → `xianlun.cn/abs/<arXiv>`（去协议头）→ 仍拦 →「先论空间 xianlun.cn，论文编号 <arXiv>」；**实测结果写进 `news/toutiao/STYLE.md` 的「先论引流实测」节** |
| 封面 | 从成片抽 1 帧做封面（自绘/自生成，🚫 水印/二维码/外链） |
| 声明 | 勾选「引用 AI」声明（与 news 线一致）；首发/原创按平台当时要求 |
| 标签 | 3–5 个：论文解读 + 领域词（如 人工智能 / 论文解读 / 大模型） |

**发布后记账（缺一不可）**

- `research/video/out/MANIFEST.md` 增 1 行：`日期 | arXiv | 时长 | 大小 | MD5 | 头条视频链接 | 状态(已发/失败原因)`
- `research/daily/<date>.html` 与 `MEMORY_RESEARCH.md` 各记一行；成片放 `research/video/out/<date>_<arXiv>.mp4`
- **若 research 侧无发布入口/权限**（CDP 不通、账号未登录、入口改版）→ 记 `BLOCKED: <原因>`，并把「成片路径 + 标题 + 简介」写到 `MANIFEST.md` 的「待代发」列 → 交 news 线下一轮代发（并在 `daily-memories-research` 记一行）

---

## 10. 依赖与常见坑

| 依赖 | 装法 | 缺失影响 |
|:--|:--|:--|
| python3 + `pillow numpy mido edge-tts` | `pip install pillow numpy mido edge-tts` | TTS/自审/混音不可用 |
| `ffmpeg` / `ffprobe` | `apt install ffmpeg` | 合成/烧字幕/自审全停 |
| `node` + `puppeteer-core` + Chrome/Chromium | `apt install nodejs npm chromium`；`cd web && npm i puppeteer-core` | 逐帧渲染不可用 |
| `fluidsynth` + SoundFont（可选） | `apt install fluidsynth fluid-soundfont-gm`（或设 `SOUNDFONT`） | 无配乐（成片仍可出） |
| 中文字体 | `apt install fonts-noto-cjk` | 字幕/画面中文变豆腐 |

**坑（2026-12-20 首片实战踩过）**

1. **场景窗口重叠 → 黑屏**：`main.js` 已改为按 `BOUND`（相邻场景中点）选当前场景 + 0.26s 淡入淡出。别改回去。
2. **字幕跨分句**（"…两次；慢放"）：`split_cues` 已改为先按 `。；？！` 切整句。
3. **配乐太弱**：`--music-volume 0.16` 听不出 → 用 `0.42`。
4. **字幕路径**：`subtitles=subs.srt:force_style=...` 必须在 `cwd=out` 下用相对路径。
5. **改文案后时长没变**：`out/tts/<id>.mp3` 有缓存 → 删掉该文件或 `--force`。
6. **Windows 控制台 GBK 打印 emoji 报错**：脚本里已 `sys.stdout.reconfigure(encoding="utf-8")`。
7. **渲染慢**：单进程 1080p ≈ 4 fps；4 进程分段并行（`--from/--to`）≈ 17 fps。
8. **Linux 无 node/chrome 的兜底**：只写 `spec.py` + `web/scene*.js` + 口播稿，把项目目录交给 supervisor 在本机 Windows 代渲（工具链已验证）。

---

## 11. 交付前 checklist（逐项打勾再发）

- [ ] `run_all.py` 跑完：`out/final.mp4` 存在，`out/review/review.md` 无红项
- [ ] 时长 120–180s、1920×1080、30fps、无削波、无黑帧、字幕在画
- [ ] 片内明标「论文解读 · 非官方 · 非结论 · 画面均为自绘」+ 片尾 arXiv 号
- [ ] 所有数字能追到论文原文（`research/video/scripts/<arXiv>.md` 核验清单）
- [ ] 示意图已标「示意」
- [ ] xianlun 中文版 200；头条视频已发；**简介含 xianlun 链接**；MANIFEST + daily + MEMORY 已记
- [ ] 成片 ≤20MB 可入 git（`git add -f`），>20MB 不入 git 只记 MANIFEST；凭证/登录态零入库

