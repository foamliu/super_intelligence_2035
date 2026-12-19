# ViaMetalOptGdsGen-001 LIVE-ONLY-C tooth de-risk — r2395 (GREEN)

**Date**: 2026-12-08 · **Session**: `designflowC_r2395_ViaMetalOpt-probe_0` (zero-residue closed) · **Verdict**: 🟢 GREEN → BUILD next session

## 0. 一句话

`EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001` (physical_verify, Lite-C, judge_layers=[L1]) 是
**通病 A（题被降级）**：原始 trace (e0024852@hfhds201, mc=545) 用 pyAether + 真 GDS 做 SRAM
bitcell DTCO 过孔/金属宽度扫描 + design-rule 检查；benchmark 提取时降级为纯 Python shape-spec
驱动生成器（几何 DRC 在 Python 里算）。本 de-risk 证明：judge 侧把候选标记 "OK" 的变体
layout JSON → 手写 GDSII → 真 `calibre -drc` (ENCLOSURE + EXT) 能区分正确候选与 B-memoriser。

## 1. 候选与 gap 确认（tongbing-A）

- **deliverable**: `via_metal_optimizer.py`，读 spec JSON + base layout JSON，扫描 via 尺寸 +
  金属宽度，做几何 DRC（enclosure / via-via space / metal space / pitch，**纯 Python**），
  输出 `report.json`（每候选 verdict OK/SKIP + reason）+ 每个 OK 变体的 `variant_*.json`
  （含 resized geometry）。
- **现有 check_static（15 cond c1-c15）**：在隐藏 spec_B/base_B 上跑候选，独立重算 DRC，
  断言 verdict 正确性、变体几何、anti-hardcode-A、malformed raises 等。**全静态**，纯文本/Python
  可做对 → 有 LIVE 提升空间。
- **B-memoriser gap**：候选可硬编 B 的 report（verdict + reason + variant geometry 全 B 值）
  过全 15 static cond（cond c8 verdict correctness 用 judge 重算 B 的期望值，B-memoriser 给
  B 值 → 匹配；cond c10 OK variant geometry 也是 B 的 resized geometry → 匹配）。**tongbing-A 确认**。

## 2. LIVE-ONLY-C tooth 设计

judge 持隐藏 **spec_C + base_C**（token-disjoint from A/B：不同 top_cell 名、不同坐标偏移、
不同候选尺寸列表、不同阈值）。

1. 上传候选 `via_metal_optimizer.py`，在 C 上跑 → `report_C.json` + `variant_*.json`。
2. 对候选标记 **"OK"** 的每个变体：judge 把 variant layout JSON 的 shapes（layer→GDS num 用
   base_C 的 `layers` map，bbox 是 nm）→ 手写 GDSII（rects per layer，r2388 writer 复用）。
3. bundled `deck_live.drc`：LAYER MAP + `ENCLOSURE v0d m1 < (min_via_enclosure_nm/1000)`
   + `EXT v0d v0dc < (min_via_via_space_nm/1000)`（v0dc = COPY v0d）。同样对 V0G 层、
   metal EXT 规则。阈值从 spec_C 读，转 micron（÷1000）。
4. 真 `calibre -drc deck_live.drc` on .75 → 真实 drc.results。
5. 断言：每个 OK 变体 → calibre 0 violation（候选说 OK 的，真工具也认 OK）。
6. **anti-hardcode tooth**：B-memoriser 给 B 的 verdict → 在 C 上把实际会 FAIL 的变体
   标 OK → calibre 在那些变体上找到 ≥1 enclosure/EXT violation → 断言失败。
7. **control**：至少一个 C 变体候选应标 SKIP → judge 跑它 → calibre ≥1 violation
   （证明 spec_C 有真实几何判别力，非退化）。

## 3. .75 实测证据（GREEN）

probe GDS（手写，500B）：m1=[0,0,600,60]nm + 5 个 v0d via：
- v_good=[100,10,114,24] margin 10nm ≥ 5（应 PASS）
- v_close=[300,3,314,17] margin 3nm < 5（应 enclosure violation）
- v_out=[500,-5,514,9] 伸出 m1 底（边界外）
- v_a=[400,20,414,34], v_b=[416,20,430,34] gap 2nm < 18（应 EXT violation）

deck（`probe.drc`，PRECISION 4000 + r2388 UNITS UU=9.5367e-10/MM=8.27e-34）：
```
LAYER MAP 88 DATATYPE 0 2001 ; LAYER m1 2001
LAYER MAP 90 DATATYPE 0 2002 ; LAYER v0d 2002
v0dc = COPY v0d
enc_v0d { ENCLOSURE v0d m1 < 0.005 }   # 5nm = 0.005um
sp_v0d { EXT v0d v0dc < 0.018 }        # 18nm = 0.018um
```

**结果**（calibre 2020.1_36.18，<2s）：
- `enc_v0d` = **1** result（v_close 的底边 margin 3<5 被抓；v_good 0；v_out 未被抓——
  ENCLOSURE 只查 inside-but-close，伸出属另一类，不影响 tooth 因候选 SKIP 那些变体）
- `sp_v0d` = **2** results（v_a/v_b gap 2<18 被抓）

**判别成立**：margin≥阈值 = 0 violation；margin<阈值 = ≥1 violation。B-memoriser 在 C 上
错标 OK 的变体必被 calibre 抓。

## 4. 关键踩坑（BUILD 时必遵）

1. **deck 值单位 = micron，不是 nm**。r2388 已示 `0.080um -> 80 DB`。本 case spec 用 nm，
   deck 阈值必须 `nm/1000`。第一版 probe 写 `< 5`（=5um=5000nm）→ 全 via 误报 17 结果。
2. **EXT 同层需 COPY**：`EXT v0d v0d` 报 `INP5 identical input layers`。改 `v0dc=COPY v0d;
   EXT v0d v0dc`。r2388 已用此模式（m1c=COPY m1）。
3. **GDS 坐标 = nm 直接写 i32**（r2388 证 1 DB = 1nm）。base_C 的 bbox 已是 nm，直接喂 writer。
4. **layer name→GDS num**：base layout JSON 自带 `"layers": {"M1":88,"V0D":90,...}`，writer
   按此映射，无需猜。
5. **ENCLOSURE 方向**：`ENCLOSURE primary secondary`，primary=v0d（被包围），secondary=m1
   （包围者）。写反会查 m1 被 v0d 包围 → 全错。
6. **v_out（伸出 m1）不被 ENCLOSURE 抓**——但候选本会对伸出变体标 SKIP（无 metal 完全包围），
   故不影响 tooth。若想抓伸出，加 `v0d NOT m1` 布尔查，但非必需。

## 5. BUILD 清单（next session，~1 full session budget）

1. `reference/.../gen_live_gds.py`：输入 variant layout JSON + layer map → 输出 GDSII
   （rects per layer；复用 r2388 writer 的 rec/i16/i32/r8/astr/boundary/rect + UNITS + DATE）。
   top_cell 用 base_C 的 `top_cell`（token-disjoint）。
2. `reference/.../deck_live.drc.template`：`__GDS_FILE__`/`__TOP_CELL__` 占位 + LAYER MAP
   （从 base_C layers map 生成）+ ENCLOSURE（每 via_layer × via_metal_layer，阈值 nm/1000）
   + EXT（via-via + metal-metal，COPY 层，阈值 nm/1000）。
3. `spec_C.json` + `base_C.json`（hidden/）：token-disjoint（top_cell `CH252_..._C`、
   不同坐标、候选列表含会 FAIL 的尺寸）。
4. `check_live(deliverable, workdir, sess)`：
   - infra_guard_live（calibre 缺→env_skip tongbing-E）
   - 上传候选 zip + 解包 + 跑 spec_C → report_C
   - 对每个 OK 变体：gen GDS + deck（填 C 阈值）→ sess.run_commands calibre -drc →
     fetch drc.results → 解析 violation count → assert 0
   - control：至少 1 个 SKIP 变体 → calibre ≥1 violation
   - anti-hardcode：report_C 的 OK 变体集必须与 judge 独立重算的 C 期望 OK 集一致
     （B-memoriser 给 B 集 → 不一致 → FAIL）
5. 非侵入包装：原 `check` → `_check_static_impl` 不动 + `check_static` 收口 + `check_live`
   + `check` 兼容。`judge_layers` [L1]→[L0,L1,L2.live]。k_check/k_rationale +3-4。
6. .75 e2e 自验：REF check_static PASS + REF check_live PASS + B-memoriser check_live FAIL
   + negative_selftest 全 FAIL。
7. 登记 `live_eval_changes.tsv`。Lite-C L2.live 38→39。

## 6. 复用面

- r2388 `gen_live_gds.py` writer 框架（rec/boundary/rect/UNITS/DATE）直接复用。
- r2388 `deck_live.drc` LAYER MAP + PRECISION 4000 + DRC RESULTS DATABASE ASCII 格式复用。
- r2388 `normalize_drcres.py` 不需要（本 case 只数 violation count，不解析 polygon）。
- r2385/r2388 `EDASession.run_commands` 调用模式（不带 workdir kwarg）复用。
