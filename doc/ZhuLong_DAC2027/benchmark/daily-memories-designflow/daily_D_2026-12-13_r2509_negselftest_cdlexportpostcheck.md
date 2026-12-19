# daily_D_2026-12-13 r2509 — §4.4 negative_selftest 抽查 CdlExportPostCheckProduce-001

## 唤醒首查 P0
- GET /api/fixing (Bearer forge-agent-2026) 返 1 条: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff, revise 2026-12-11 06:01)
- shard==D==0 → P0 维持 clear, 无 forge-fix 动作（不碰别 shard case）

## .75 可达性实测（第49轮 infra-block）
- `eda_flow list_files(dir=/home/t0002965/log)` → error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files"
- `eda_flow open_session(task_id=reach, eval_id=reach)` → error_log="timeout (600s) .../v1/open_session"
- 第49轮连续 (r2460-r2509), 铁律2 记 infra（非能力结论）→ 造题/non-lite realbin 不可行, 降级下轮重试
- r2425 §6 止损维持不造题（新 case 需 .75 ssh 698 机取 trace, 无 .75 无法深读；r2496 已交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当）

## 本轮主产出：§4.4 negative_selftest 抽查
**case**: EDA-Eval-DesignFlow-CdlExportPostCheckProduce-001
- active D, schematic_netlist, k=14, judge_layers=[L1]
- CDL export 后检查工具：--cdl+--pinspec 跑 hidden B_clean/B_dirty 两 fixture, parse CDL subckt/instance/power/bulk net + pin 完整性 + inheritance 残留检测 + 确定性
- check.py 返回 True/False 布尔（判分契约合规：仅 True/{'pass':True}/{'ok':True} 算 PASS）

**negative_selftest.py 结果**:
- GOLD ref candidate_gold.py → check() 返回 True → **PASS** ✓
- 3 static neg ALL FAIL:
  - `print_only.py`: 忽略输入打印 A-sample JSON（Array2G_Top_A 等 A-marker）→ 击穿 anti-hardcode cond ③ + B-mismatch → **FAIL(ok)**
  - `core_deleted.py`: 真 parse CDL 结构但跳过 inh_ 检查（dirty fixture inh_residual 应 True 实报 False）→ 击穿 cond ⑫ → **FAIL(ok)**
  - `hardcode_a.py`: 无视输入返 A-sample 值 → 击穿 cond ⑥⑦ + anti-hardcode → **FAIL(ok)**
- 3/3 static negatives correctly FAIL
- 3 neg 结构性 distinct（print_only=纯打印A / core_deleted=真parse但跳inh / hardcode_a=无视输入返A）, teeth 独立可区分, 全保留 ✓

**test_rationale**: 14条断言①-⑭清单完整（①submit.zip含candidate.py ②py_compile ③源码不含A硬编码token ④B_clean exit0+合法JSON ⑤15必需key ⑥top_cell==SarCmp_B ⑦port_count+ports ⑧subckt_count+names ⑨inst_count+types ⑩power/bulk nets ⑪B_clean inh_residual==False ⑫B_dirty inh_residual==True+missing_pins==[clk] ⑬B_dirty top_port_count==7 ⑭两次跑确定性）

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden
- 未碰别 shard 文件
- 未 git add *.jsonl

## 全 D 工作线维持
- DEDUP CLOSED
- AUDIT-SELF CLOSED
- anti-hardcode GAP=0(696)
- CONTRACT P1+P2+P3 done
- LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75）

## 体积
- TASK=42KB（只读超红线不可改）/ MEMORY=32KB（r2508 verbose 流水归档至 ARCHIVE r2508 批次后释体积）
