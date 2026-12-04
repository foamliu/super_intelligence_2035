# deepread — 1796280473658_gx8ey (liwan / hfeg0pgn030 / mc592)

**电路**: `drcpa_work/wl_zl_AG_VbpAmpCore/schematic`（610 shapes / 97 instances）
**用户意图**: 读 schematic 里的 design note（关键词 `*Layout`，`*` = 模糊/通配搜索），
按 note 标注的匹配方式自动生成 layout（MOS 管共质心匹配）。

## 任务演进（526 msgs）

1. **msg 0-88**: agent RAG 搜索 pyAether note/annotation API（emyTextGetText /
   emyObjectIsText / dbOpenCVByType / emyDesignGetTopBlock），打开 schematic，
   找到 2 个 design note：`Input pair layout` @dbu(-613,964)、
   `Current mirror Layout` @dbu(-593,1724)。note 附近标注区有 A1/B1/C1/D1 短标签。
2. **msg 89-110**: 用户更正「`*` 代表模糊搜索」。agent 读全标注区标签栅格，
   发现 ABBA 共质心结构：
   - Input pair（4 行 × 10 列，8 real + 2 dummy）：`O B B A A B B A A O` /
     `O A A B B A A B B O`（A1/B1）+ `O B B A A B B A A O` / swap（A2/B2）
   - Current mirror（4 行 × 10 列）：C1/D1 + C2/D2 同构
   - label→实例映射：A1→MN9<0:7>、A2→MN5<0:7>、B1→MN8<0:7>、B2→MN2<0:7>、
     C1→MP6、C2→MP9、D1→MP7、D2→MP8
3. **msg 111-410**: pyAether 沙箱（10.129.8.133:48765）全程死锁
   （emyInitAether 超时 / Connection refused），agent 无法真跑 layout 生成，
   转写 paste-in-console 脚本（paste_in_aether.py / abba_layout_console.py /
   sdl_abba_layout.py），用 dbCrtInst / aeGuiSdlGenFromSch 放置实例。
4. **msg 411-475**: 用户要求「重新规划，生成 Python Console 脚本」+
   「器件尺寸/instance name 一致」+「匹配方式要跟 layout note 一致」。
   agent 写 `_validate_decode.py` 本地纯逻辑验证 ABBA 解码（不依赖 Aether），
   确认 4 行反转、A/B 分侧、实例映射、共质心质心重合。
5. **msg 476-526**: 用户「清理上下文」结束。脚本最终未在真 Aether 里验证
   （沙箱死锁），但离线解码逻辑已验证。

## 抽离的离线可判分子任务

**读 note + 解码 ABBA grid + label→实例映射 + 共质心校验 + placement plan 生成**。
不依赖 pyAether 沙箱（沙箱在 trace 里全程死锁），用 fixture JSON 模仿
shapes/instances API 输出，判分器用隐藏 fixture 验证解码正确性 + 反硬编码。

## 关键技术点
- note 模糊匹配 = `NOTE_KW in text.lower()`（含 "layout" 子串）
- 标注区 x<0，标签正则 `^[A-Z][0-9]$`，`O` = dummy
- 行按 y 聚类（差 ≤60 dbu），note 拥有其正上方最近行（note_y ≥ row_y 取最小）
- 实例映射靠 instances[].label 字段
- 共质心：两 flavor 质心重合（跨外换行 x 集合相同 → distance=0）+ 相邻行 flavor 互换 + 首尾 dummy
