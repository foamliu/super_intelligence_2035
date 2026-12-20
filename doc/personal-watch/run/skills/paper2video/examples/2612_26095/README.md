# 示例：arXiv:2612.26095（Screen Time Is Not World Time）

> 2026-12-20 首个成片（`research/video/out/2026-12-20_2612.26095.mp4`，119.8s / 1920×1080 / 30fps）。
> 这是 `paper2video` skill 的**完整可跑参考实现**——做新的一期时，照抄这套结构改名/改内容即可。

## 文件对应

| 文件 | 说明 |
|:--|:--|
| `spec.py` | 口播文案（16 句 / 424 汉字）+ 论文元信息 + 时长参数（`TARGET_MIN/MAX`） |
| `web/scene1.js` | 场景 1 · 两个时钟（视频卡片 + 播放条 + 世界时间轴） |
| `web/scene2.js` | 场景 2 · 同步图 / 三面板（重播·慢放·冷开场）/ 两个答案 |
| `web/scene3.js` | 场景 3 · 模型答错 / TwoclockBench 数字 / 9 模型刻度 / 同步对照 |
| `web/scene4.js` | 场景 4 · 事件表 / TwoclockMix→表→答案 / 命名 DTR |
| `web/scene5.js` | 场景 5 · 分数区间 / 通用问答数轴 / 可核对表 / 片尾卡 |
| `timings.example.json` | 实测时间轴（`01_tts.py` 生成，动画与字幕同源） |

公用引擎（`web/lib.js`、`lib2.js`、`main.js`、`index.html`、`record.mjs`）**不用改**，`new_project.py` 会自动拷进新项目。

## 复用要点（做下一期时照着改）

1. `spec.py`：换 `PAPER` 与 `SCENES`（每句一个 `(id, 文本)`；id 供 `scene*.js` 里 `L('l3_2').start` 取时间）。
2. `scene*.js`：每期重写画面；用 `lib.js` 的图元（`panel/ribbon/axis/chip/arrow/dot/check/cross/mathLine/tLabel/eventTable/miniClockMap/checkBadge` + `text()`）。
3. 时间锚点：**只依赖 `L('<line_id>').start`**，不要写死绝对秒数 → 文案改了画面自动跟着走。
4. 场景入口函数名固定：`scene_s1` … `scene_s5`；`main.js` 按 `timings.scenes` 的边界做淡入淡出。
5. 三块「3b1b 基因」：深色点阵底 + 双色语义（本片：蓝=屏幕时间，绿=世界时间）+ 缓动入场/数字滚动。
