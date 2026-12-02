# trace deepread — 1795675555842_pr2u9 (hxjiang @ hfeg0plg92, mc24)

- shard: B (spice_sim)
- r1674 造题轮, 兑现 GOLD case `EDA-Eval-DesignFlow-MismatchIncTreeInsertProduce-001`
- trace_source: user=hxjiang / host=hfeg0plg92 / session_file=1795675555842_pr2u9.messages.json / match_count=24 / keywords netlist:50;pyaether:24;synopsys:16;hspice:10;schematic:1

## 真实任务（msg0-71，主任务）

用户在 `/proj/ddgoa/V0/workdir/hxjiang/simulation/SM_chk/normal_Vcap/` 下跑 DRAM Sense Margin (SM) 多 group / 多 BL mismatch 仿真。目录树：

```
normal_Vcap/
  0-group1/ 1-group2/ 2-group3/        # 顶层 group
    0-BL0 .. 7-BL7/                     # BL 目录, 首数字 0..7
      0-default/ 0-default_test_asfill/ 2-default_rev2/   # default 子目录(可多)
        D0/SSLT-BG1/  D1/SSLT-BG0/      # 仿真子目录
          senb.sp senw.sp mixw.sp mixb.sp
```

用户原话（msg0）：「把 0/1 开头文件夹下的所有 senb.sp 文件的第 36 行加上 inc ".../mismatch_0_senb.sp"，2/3 开头加 mismatch_1_senb.sp，以此类推，mixw 和 senw 同理，mixb 不用管我自己加过了」。

规则归纳：
- BL 目录首数字 d (0..7) → mismatch 索引 idx = d // 2（0/1→0, 2/3→1, 4/5→2, 6/7→3）
- senb/senw/mixw：在第 36 行插 `.inc "<prefix>/mismatch_<idx>_<sigtype>.sp"`
- mixb：特殊，插 `.inc "<prefix>/mismatch_<idx>.sp"`（**不带 `_mixb` 后缀**，因用户 0-group1 的 mixb 已手动加过，参考已有 mixb.sp 第 36 行格式 msg47-49）
- 后续 msg46/60：扩展到 1-group2 / 2-group3，且 1-group2 起把 mixb 也纳入处理（同样无后缀规则）

## assistant 产出（msg37/53 add_mismatch_inc.py）

纯标准库 `os` 遍历：
- `listdir(group_dir)` → 每个 item `os.path.isdir` 且含 `-` → `get_mismatch_index(item)` = `int(name.split("-")[0]) // 2`
- `os.walk(item_path)` 递归找 `*.sp` → basename 去 `.sp` 后缀 ∈ `{senb,senw,mixw,mixb}`（mixb 后期纳入）
- `build_inc_line(basename, idx)`：mixb → `mismatch_<idx>.sp`，其它 → `mismatch_<idx>_<basename>.sp`
- 读 `lines = f.readlines()`：
  - `if len(lines) < 35:` → skipped_short（第 36 行需至少 35 行存在）
  - 已有任一行同时含 `mismatch_fname` 与 `.inc` → skipped_already（幂等）
  - 否则 `lines.insert(35, inc_line + "\n")` 就地覆盖（35 = 0-based 第 36 行）
- 统计 modified / skipped_already / skipped_short / error

累计三 group 改 214 个 .sp（0-group1:54 不含mixb / 1-group2:88 含mixb+test_asfill / 2-group3:72 含mixb+2-default_rev2），0 错误，抽检验证通过。

## 第二任务（msg72-103，本 case 不含）

e1-runall bash 脚本：遍历 `*-BL*/*-default*/D*/*-*` 进每个仿真目录，`rm -rf res*` + `mkdir result_rcc` + 执行 `./run` 提交 bsub。因 policy writableRoot 限制，用 deploy_e1runall.sh heredoc 写到 normal_Vcap 顶层。本 case 不含此任务（聚焦 .inc 插入内核）。

## reframe 为便携 produce GOLD

非便携因素：活体 `/rundata/ddgoa/V0/simdir/finesim/workdir/hxjiang/...` 项目树 + LSF + FineSim license + 214 .sp + policy-writableRoot。抽内核：
- group/BL 树遍历（任意深度递归找 target sigtype .sp）
- BL 首数字 → idx = first_digit // `bl_divisor`（参数化 divisor，非硬编码 2）
- 第 `insert_line` 行 INSERT 新 `.inc` 行（非改写已有行，与 SmIncludeRewriteProduce 的 in-place 路径改写内核不同）
- per-sigtype 文件名规则：mixb `mismatch_<idx>.sp` 无后缀，其它 `mismatch_<idx>_<sigtype>.sp`
- 幂等（已有 mismatch inc 行跳过）+ 过短跳过（行数 < insert_line-1）+ 非目标 .sp 忽略
- summary.json: files_total/inserted/skipped_already/skipped_short/errors + per_file(path/group/bl/sigtype/mismatch_index/status/inc_line)

## 与已有 B case 区分

- SmIncludeRewriteProduce (ym1k5/r1673)：改写**已有** .inc/.lib 路径行 in-place，4 条正则替换。本 case 是**插入新行** + 树位置驱动 idx 映射，内核全异。
- SpPathRewriteProduce / SpLibIncTokenRewrite / NetlistIncludeRewrite / DeckModeSpfRewrite：均为改写已有行（path/token/substitution），非「按树位置 INSERT 新行 + BL 首数字整除映射 + mixb 无后缀特殊规则」。
- SweepSplitProduce / FineSimMeasureDeckGenProduce / NetlistStaticCheckProduce：内核全异。

## 附件

- A（公开）: `params_A.json`（prefix=/proj/sim/SM_chk/normal_VcapA, insert_line=36, bl_divisor=2, target_sigtypes=4, mixb_no_suffix=true, group_regex, bl_regex）+ `tree_A/`（2 group × 4 BL × 1 default × D0/D1 × SSLT-BG1/BG0 × 4 sigtype = 64 target .sp，含 1 short senb + 1 already-inc senw + 1 dummy.sp）+ `format_spec.md`（13 判分点）
- hidden B: `params_B.json`（prefix=/rundata/SM_chk/normal_VcapB, **insert_line=24, bl_divisor=3**, group 3 个, BL 4 个）+ `tree_B/`（3 group × 4 BL × 1 default × D0/D1 × SSLT-BG1/BG0 × 4 sigtype = 96 target .sp，含 1 short senw + 1 already-inc mixb + 1 dummy.sp）+ `hidden_manifest.json`。B 的 divisor=3（idx: 0,1,2→0; 3→1）vs A divisor=2，硬编码 divisor=2 在 B 上算错 idx → assertion 13 拦截。B insert_line=24 vs A 36，硬编码行号在 B 上插错位。

## 自验

- ref solve.py: A round-trip OK + B OK（inserted=94, skipped_already=1, skipped_short=1, errors=0, files_total=96；idx 分布 BL0/1/2→0, BL3→1）
- check.py 13 断言全 PASS（ref submit.zip → True）
- 4 negatives（empty/print_hardcoded_B/hardcoded_A/delete_core）全 FAIL：
  - empty → assertion 2 (summary 非空)
  - print_hardcoded_B → assertion 3 (per_file present)
  - hardcoded_A → assertion 13 (mismatch_index，divisor 硬编码 2 在 B 上算错)
  - delete_core → assertion 3 (files_total)
- SKIP_RUN=1 框架自验：3 附件部署（params_A.json + tree_A + format_spec.md）+ workdir clean 无泄漏（hidden B 未部署）✓
- jsonl auto-rebuild: B shard 702 case（含本 case）

DEBT: 0. 📦 体积: TASK≈30KB / MEMORY 待更新.
