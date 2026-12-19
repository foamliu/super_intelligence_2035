# Deepread: zwp5w — NTN_LV HSPICE .ms*.csv 结果提取合并

- **session**: 1796022586396_zwp5w.messages.json
- **user/host**: ylhu @ hfeg0plg92
- **mc**: 15 (hspice:36;netlist:7)
- **domain**: spice_sim
- **nmsgs**: 37
- **claimed**: r2247 (2026-12-11)

## 用户意图

用户在 `/rundata/m2701/V0_DDR2/simdir/finesim/workdir/ylhu/simulation/11V2B_TF/Irw/4/python` 做 NTN_LV (NTN 低阈值) 器件表征仿真。第一步脚本 `ntn_sim.py` 已跑完，结果输出到 `NTN-REV01-SIM/` 目录。用户要一个 Python 脚本提取所有 `.ms*.csv` 结果，合并到一个 CSV，并标记 DOE 条件。

## 数据格式

**文件名格式** (DOE 条件编码):
```
T{temp}_VBLH{vblh}__VKB{vkb}_W{w_nm}_L{l_nm}_{corner}.ms{N}.csv
```
例: `T-40.0_VBLH0.95__VKB-0.7_W1000.0_L36.0_ss.ms0.csv`

**每个仿真工况产出 4 个 ms 文件**，各含不同 .measure 参数子集:

| 文件 | 列 |
|---|---|
| .ms0.csv | vg, idsat_raw, idsat, idlin_raw, idlin |
| .ms1.csv | vd, vtsat_raw, vtsat, vgs1, vgs2, ids1, ids2, sssat, temper, alter# |
| .ms2.csv | vd, vtlin_raw, vtlin, vgl1, vgl2, idl1, idl2, sslin, dibl, temper, alter# |
| .ms3.csv | vd, idoff_raw, idoff, isoff_raw, isoff, igoff_raw, igoff, iboff_raw, iboff, temper, alter# |

**文件内容格式** (PrimeSim HSPICE $DATA1):
```
$DATA1 SOURCE='PrimeSim HSPICE' VERSION='V-2023.12-SP1-1 linux64' PARAM_COUNT=1
$OPTION MEASFORM=3
.TITLE '*modified hspice netlist from python|ntn batch sim'
<col_header_comma_separated>
<data_row_comma_separated>
```

## assistant 产物

`extract_ms_results.py`:
1. CLI: `python3 extract_ms_results.py [sim_dir] [out_csv]`
2. glob `*.ms{0,1,2,3}.csv` 文件
3. 正则解析文件名提取 DOE 条件 (Temp, Vblh, Vkb, W, L, Corner)
4. 按 basename 分组 (4 ms 文件/工况)
5. 解析每个 ms 文件: 跳 3 行头 ($DATA1/$OPTION/.TITLE), 读列头+数据行
6. 合并: 条件列 + ms0 参数 + ms1 参数(去 temper/alter#) + ms2 参数(去) + ms3 参数(去)
7. 输出 CSV: `Temp(C),Vblh(V),Vkb(V),W(nm),L(nm),Corner,BaseName,MS_Sources,<29 params>`

实测: 512 文件 → 128 工况 → 29 参数/行, exit 0.

## 合成计划

**task_id**: EDA-Eval-DesignFlow-MsCsvMergeExtractProduce-001
**L1** (pure Python CSV parse/merge, no HSPICE run — .ms*.csv 是 post-sim 文本输出, honest reframe)

**reframe**: SUT 写 `extract_ms_results.py`, 输入 sim_dir → 解析所有 .ms{0,1,2,3}.csv → 文件名提取 DOE 条件 → 合并 4 ms 文件参数为一行 → 输出汇总 CSV.

**config A** (visible): 3 工况 × 4 ms = 12 文件 (T-40/VBLH0.95/VKB-0.7/W880/L36/ss, T25/VBLH0.90/VKB-0.6/W1000/L40/tt, T125/VBLH0.85/VKB-0.5/W1100/L36/ff)
**hidden B**: 4 工况 × 4 ms = 16 文件 (不同 temp/vblh/vkb/w/l/corner + 不同参数值反硬编)

**check.py ≥12 断言**:
a. zip 合法含 extract_ms_results.py
b. py_compile 通过
c. B 跑通 rc=0 产 CSV
d. CSV 行数 = B 工况数
e. CSV 含条件列 (Temp,Vblh,Vkb,W,L,Corner)
f. MS_Sources 列 = "0+1+2+3" 全行
g. Temp 从文件名解析正确
h. W/L 从文件名解析正确
i. ms0 参数 (Idsat,Idlin) 匹配 B 独立解析 ground truth
j. ms1 参数 (Vtsat,SSsat) 匹配
k. ms2 参数 (Vtlin,SSlin,DIBL) 匹配
l. ms3 参数 (Idoff,Isoff,Igoff,Iboff) 匹配
m. 反硬编: A 跑结果 ≠ B 跑结果 (条件+值不同)
n. 确定性: B 重跑 3 次 md5 一致

**3 negative**: empty-shell / print-only / hardcoded-A
**k_check**: 14, **k_rationale**: 14
