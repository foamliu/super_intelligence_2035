# Deepread: 1796401398649_l7jbi (shaoli@hfeg0pkn002, mc117, eda_other)

## Session
- **User**: shaoli
- **Host**: hfeg0pkn002
- **Session file**: 1796401398649_l7jbi.messages.json
- **Match count**: 117
- **Domain**: eda_other (PRC skill — PDK/工艺支持)

## Real Task
shaoli 参照 `/home/shaoli/.cline/skills/prc/SKILL.md` 基于 ITF `V1_itf_ddgoa_v0d1_Rev01_t02` 生成一版 PRC config，用 PDK 包 `lpe/apps/imctf/runset/calibre/cxmtG4C/current/ddgoa/V1_package_ddgoa_v0d5_Rev15` 来 run。

PRC skill 分 Step1（config.table + lpe.config 生成）和 Step2（LPE 提交流程）。本 case 聚焦 Step1 的 config.table 生成。

## Step1 核心脚本: gen_prc_table.py (549 行)

### 输入
`config/metal_ranges.<ITF>` — `#` 前缀 6 字段数组行（`###Array###` 段头跳过）：
```
#Metal Wmin Wmax Smin Smax Length
```

### 算法: piecewise power-law 前密后疏
1. `parse_array_lines`: 解析 `#` 行，6 字段 → dict{metal, wmin, wmax, smin, smax, length}
2. `generate_values_piecewise(vmin, vmax, npoints=15, power=2.0, n1=11)`:
   - split_ratio = 0.0273（2.73%），split_val = vmin + (vmax-vmin)*0.0273
   - 前段 n1=11 点在 [vmin, split_val]：`val = vmin + (split_val-vmin) * (i/(n1-1))**power`
   - 后段 n2=4 点在 (split_val, vmax)：`val = split_val + (vmax-split_val) * (i/n2)**power`，i=1..n2-1
   - 末点追加 vmax
   - 返回 vals[:npoints]
3. `snap_to_grid(vmin, vmax, vals, grid=0.001)`:
   - q = round(v/grid)*grid
   - q = max(q, prev+grid)（严格递增，最小间距=grid）
   - 末点 = round(vmax/grid)*grid（边界固定）
   - 容量检查：max_points = int((vmax-vmin)/grid)+1，n>max_points 报错
4. `format_values`: `%.3f` 格式化，rstrip('0').rstrip('.')（0.390→0.39），逗号连接

### 输出
4 列 config.table（`Metal W1,...,W15 S1,...,S15 Length`），供 Step2 消费。

### 副作用
脚本末尾尝试读 `data/skill_cfg` 生成 `lpe.config.<ITF>`（读 process/project/pdk），沙箱无 skill_cfg 时 SystemExit——但 config.table 在此之前已成功写出。`step1_gen_config.py`（713 行 wrapper）捕获此副作用。

## A 输入（重建，verified MATCH）
```
###Array###
#M0A 0.027 2.7 0.027 2.7 317
#M1 0.05 1.47 0.05 5 317
#M2 0.09 1.48 0.085 9 317
```
在 .75 上用真 gen_prc_table.py 验证：输出与 trace msg 30 的 config.table 逐字节一致。

## Case 交付
- **Case ID**: EDA-Eval-DesignFlow-PrcConfigTableGen-001
- **Domain**: eda_other
- **Judge layers**: [L0, L1]
- **k_check**: 16
- **Deliverable**: gen_prc_config.py（纯 Python stdlib CLI 生成器）
- **A 档**: trace-faithful（shaoli U#0 原话逐字入 prompt + metal_ranges_A.txt 附件）
- **B 档**: 3 变体（B1=5 层 MX1-MX5 / B2=1 层 TM1 / B3=2 层 MT1-MT2），结构异于 A
- **独立 oracle**: check.py 结构性断言（4 列/15 点/递增/边界/grid-snap/无重复/前密后疏 ratio<0.3）+ A/B1 ground-truth 精确匹配（与 .75 真 gen_prc_table.py 逐字节核验）
- **核心智力点**: piecewise power-law 前密后疏（split_ratio=0.0273 前段 11 点密集 + 后段 4 点稀疏）+ snap_to_grid 严格递增去重 + 末点边界固定
- **反硬编**: A 金属名 M0A/M1/M2 不出现在 B 输出 + B 金属名必须出现
- **5 negatives**: noop_empty / fake_print_only / naive_linear_spacing（线性非 power-law，前密 ratio≈1.0 FAIL）/ hardcode_a_output（A 名泄漏 B）/ core_deleted + empty_zip
- **.75 自验**: ref solution 编译 OK + A/B1/B2/B3 输出全部与真 gen_prc_table.py MATCH

## 选取理由
- eda_other 域，与近期 r2011(pnr_signoff)/r2012(verification) 不同域，good coverage
- Step1 config.table 生成自包含、无 EDA license 依赖、L1 offline 可判
- 算法有明确智力内容（power-law + grid-snap），naive 线性采样可被前密断言击败
- trace 干净（117 msg，single closed-loop），输入可从输出重建并验证 MATCH
