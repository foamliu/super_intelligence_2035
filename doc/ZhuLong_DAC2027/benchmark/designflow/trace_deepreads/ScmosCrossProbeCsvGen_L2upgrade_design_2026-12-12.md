# ScmosCrossProbeCsvGen-001 — L2.live 升级施工设计（v1）

> 状态：设计（未实施）。决策来源：forge 核验员 revise 2026-12-11 05:15「该任务需要使用 EDA 工具，实际任务需要利用到 aether 工具…交付件应为 pyaether（python）代码」。
> 本文档供 C-shard full-budget session 执行。**先读 r2430 pyAether 突破段**（MEMORY line 2 + forge_fix_L2upgrade_design_2026-12-10.md 末段）。

## §A 决策与范围

1. **升级内容**：判分器从 L1（解析预烤 fullmap_A.json）升 L2.live（候选用 pyAether 真 open Aether lib → walk hierarchy LP5TOP→I_C_Top→…→SCMOS leaf inst → 产 cross-probe CSV）。
2. **候选侧交付物变化**：`build_records.py`（解析 JSON）→ `build_records_pyaether.py`（真 pyAether 脚本）。CLI 不变（仍 `<fullmap> <scmos_master> -o <csv>` 的等价：候选脚本接收 judge 提供的 Aether lib 名 + 顶层 cell + scmos_master 列表，产 CSV）。
3. **judge 侧 live 消费**：check_live 经 eda_flow run_code(host=aether) 跑候选脚本，在 judge 自备的 minimal Aether lib fixture 上，断言产出的 CSV 与 judge 独立计算的期望逐行一致。
4. **go/no-go**：.75 pyAether open_session 超时（本 session 实测 timeout 600s ×2）→ infra 铁律2 降级，下轮 .75 恢复后先跑 §D probe 闭环再施工。

## §B r2430 pyAether 突破事实（已验证，勿再探）

- `dbCreateLib(LIB, attachTechLib="basic")` 落盘 ✅（cxmt10G3_LP/TECHLIB/zlc_work 全 created=False，**只有 basic 可用**）
- `dbNewCellView(LIB, cell, "layout", "maskLayout")` → emyDesign ✅
- `emyPointF(x,y)` 两参数；`emyBoxF(x0,y0,x1,y1)` 四参
- `dbCrtInst(cv, point=pt, lib=LIB, cell=cn, view="layout", inst="I0")` → emyInst ✅ **非 None**
- `dbOpenCV(lib, cell, view)` 同 session → emyDesign ✅
- **`cv2.instances` 属性 → tuple of emyScalarInst ✅**（readback 关键！）
- **inst.name / cellName / libName / origin / orient 全可读**（origin=(0,10) 等可验）
- cv2.bbox / cellName ✅
- **readback 必须同 session**（跨 session lib 未注册 dbOpenCV 返 None）
- **剩余 blocker（非本案需要）**：rect 创建（basic tech lpps=() 无 layer）——本案只做 inst hierarchy walk，不创建 rect，无 blocker。

## §C trace 反查要点（xiwang @ hfeg0pkn005, session d0ild, mc520）

- 真实任务：DDGOA V0 Aether/OA 库里，从 LP5TOP 顶层向下扫「父→子→真实实例名」成 fullmap.json，再按 SCMOS 族 cross-probe CSV。
- trace 中 fullmap 是 pyAether 脚本产出的（不是手写）——L2 升级 = 让候选复刻这个产出动作。
- 实例名形态：编号式 I4、总线 I17<1:0>、CDF 自动名 I_ScmosEnBufNewN500。
- numbered_only 策略：只留 I<数字> 和 I<数字><a:b>，丢 I_ 开头 + 含 buf。
- 总线展开：I17<1:0> → I17<0>, I17<1>（位号小在前）。
- hierPath 规则：/XI_C_Top. + 逐级 X<instName> 用 . 连接，LP5TOP 层不出现。

## §D judge 侧 minimal Aether lib fixture 设计（待 .75 探测确认）

**目标**：judge 自备一个 minimal Aether lib（`judge_scmos_probe`），含 3 层 hierarchy，让候选 pyAether 脚本 walk 出 inst 名。

**fixture 结构**（全部用 basic tech lib，只创 inst 不创 rect）：
```
LIB = judge_scmos_probe
  LP5TOP (top, maskLayout)
    inst I_C_Top -> I_C_Top (cell, maskLayout)
      inst I0 -> SCmosLeafA (cell)
      inst I1 -> SCmosLeafB (cell)
      inst I17 -> SCmosLeafA (cell, bus I17<1:0>)
  I_C_Top (cell, maskLayout)
    inst I0 -> SCmosLeafA
    inst I1 -> SCmosLeafB
    inst I17 -> SCmosLeafA
  SCmosLeafA (cell, maskLayout)  # leaf, no insts
  SCmosLeafB (cell, maskLayout)  # leaf, no insts
```

**probe 闭环（go/no-go 门，.75 恢复后先跑）**：
1. `dbCreateLib("judge_scmos_probe", attachTechLib="basic")`
2. 创 4 个 cellview（LP5TOP/I_C_Top/SCmosLeafA/SCmosLeafB）
3. 在 I_C_Top 里 `dbCrtInst` ×3（I0→A, I1→B, I17→A）
4. 在 LP5TOP 里 `dbCrtInst` ×1（I_C_Top→I_C_Top）
5. `dbCheckAndSaveDesign` 各 cv
6. `dbOpenCV(LIB, "LP5TOP", "layout")` → `cv.instances` → 确认读到 I_C_Top
7. `dbOpenCV(LIB, "I_C_Top", "layout")` → `cv.instances` → 确认读到 I0/I1/I17 + name/cellName 可读
8. 全 GREEN → go；任一 None/空 → 停，汇报，不硬编码。

**关键问题待探**：pyAether 是否有「open parent CV → 遍历 sub-inst → 递归 open sub-cell CV」的 hierarchy walk API？r2430 只验了单层 inst readback。需探 `aeFindHierarchy` / `emyDesign.instRefs` / `emyBlock.getInsts()` / `emyInstHeader.getInsts()`（r2427 MEMORY 提到的 search_apis 命中）。

## §E L2.live check_live 设计（go 后落）

**非侵入包装**：原 `check` → `_check_static_impl`（一字不动，仍验 CSV 格式/schema，用 A 输入）+ `check_static` 收口 + `check_live(sess)` 新增 + `check` 兼容。

**check_live(sess)** 断言（编号续 static 后，目标 6-8 条）：
1. 候选脚本能 import pyAether（`emyInitAether` 不崩）
2. 候选脚本接收 judge lib 名 + 顶层 cell + scmos_master 列表，经 `sess.run_code(lang=pyAether, host=aether)` 执行
3. exit 0 + 产出 CSV 文件
4. CSV 表头 = `item,hierPath,dbType,instName,libName,cellName,viewName,propertyName,propertyValue,findByProperty`
5. CSV 行数 = judge 期望（fixture 3 leaf inst × 总线展开 = 4 行：I0/I1/I17<0>/I17<1>）
6. hierPath 逐行与 judge 独立期望一致（/XI_C_Top.XI0. 等）
7. instName = hierPath 末段
8. 反硬编码：换一组 inst 名（B fixture）跑，CSV 行随之变（非硬编 A 名）

**judge 侧资产**：minimal Aether lib fixture（judge_scmos_probe）+ 期望 CSV（judge 自己 walk 出来的 golden）。fixture 可在 check_live 里现建（每次 probe session 新建 lib，basic tech，不污染）。

## §F 候选侧 prompt 重写要点

- 交付物从 `build_records.py`（解析 JSON）改为 `build_records_pyaether.py`（真 pyAether）。
- 明示：judge 会经 eda_flow 在 .75 真 Aether 上跑你的脚本，lib 名 + 顶层 cell + scmos_master 列表由 judge 给。
- 披露 pyAether API（emyInitAether / dbOpenCV / cv.instances / inst.name/cellName）—— 不手把手教，但告知可用 API 面（trace 一致）。
- 保留 CSV schema + numbered_only + 总线展开 + hierPath 规则（这些是判分契约，不变）。
- judge_layers: `['L0','L1','L2.live']`。

## §G negatives（L2 增量）

- `no_pyaether_import.py`：不 import pyAether，硬编 CSV → check_live 崩
- `hardcode_a_names.py`：真 import pyAether 但不 walk，直接 print A 的 inst 名 → B fixture FAIL
- `empty_walk.py`：walk 但不收集 inst（insts=[]）→ CSV 空 → FAIL

## §H 实施步骤（full-budget session）

1. .75 恢复后跑 §D probe（go/no-go 门）
2. go → 建 minimal fixture lib + golden CSV
3. 写 check_live（§E）+ 非侵入包装
4. 写 reference `build_records_pyaether.py`（真 walk）
5. 写 3 negatives + negative_selftest 注册
6. 改 case JSON prompt + judge_layers + test_rationale + test field sync
7. 自验：ref PASS + 3 neg FAIL + §4.9 trio
8. Lite sync + live_eval_changes.tsv 登记
9. forge POST /fix

**预算**：单 case full session ~40-60min（probe + 包装 + ref + negs + 自验）。

## §I 不改动项

- 原 L1 check.py 的 14 条 static 断言（a-n）一字不动 → `_check_static_impl`。
- A 输入（fullmap_A.json / scmos_master_A.txt）保留作 static 用。
- golden_A.csv / golden_B.csv 保留。

—— 完 ——
