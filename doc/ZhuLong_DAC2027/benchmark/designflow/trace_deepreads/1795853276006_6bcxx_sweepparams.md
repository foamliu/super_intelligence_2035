# Deepread — 1795853276006_6bcxx (e0039396 @ hfeg0plg72, mc=61, spice_sim)

## 真实任务
用户调用 SA_SWEEP_PARAMS skill，基于 `/home/e0039396/Desktop/OCSA test/OCSA/OCSA /sweep_dVn_t_oc/D1/` 下的
`ocsa.sp` + `ocsa.netlist` + `sweep params` 文件，生成参数扫描网表树。

## 关键源文件

### sweep params（原文件名带空格 "sweep params"）
```
dvn = -100 m, 100m step 5m;
dvp = 0;
t_OC= 0.1 n, 3 n, step 0.1n
```
- dvn: 扫描 -100m..100m step 5m → 41 值（含 0）
- dvp: 固定 = 0（原 .sp 为 '+60m'，覆盖为 0）
- t_OC: 扫描 0.1n..3n step 0.1n → 30 值
- 扫描组合 = 41×30 = 1230 leaf（dvp 不入 folder 名）

### ocsa.sp 关键 .param 行
```
.param t_oc='1.5n'
.param dVn='-60m'
.param dVp='+60m'
.param dvthcm='0m'
.param vad2='0m'
```
+ 大量固定 .param（Pre_V, VLP, t_eq, t_cs, VDD, R_WL, N, M...）+ .tran 0.1p 50n UIC + .MEASURE 块。

### 参数名大小写陷阱
spec 用 `dvn`/`t_OC`，.sp 用 `dVn`/`t_oc`。folder 名用 **.sp 的大小写**（dVn, t_oc），非 spec 的大小写。
patch_param 正则大小写不敏感匹配 `.param <name>=`。

## 最终成功脚本逻辑（sweep_gen.py，msg75+ run_approved_command exit 0）

### patch_param 正则（工作版，来自 reference gen_sweep_n_toc.py）
```python
re.sub(rf"(\.param\s+{re.escape(param_name)}\s*=\s*)(['\"]?).*?\2",
       rf"\g<1>'{value_str}'", line, count=1, flags=re.IGNORECASE)
```
- 匹配 `.param NAME='...'` / `.param NAME="..."` / `.param NAME=bare`
- 替换为 `.param NAME='value_str'`（统一单引号）
- 大小写不敏感

### folder 命名（segment_name）
- depth = 扫描参数个数（A=2）
- level k segment: `sweep params_` + 各参数用 `_` 连接，前 k 个带 `=value`，其余只带名字
  - level 0: `sweep params_dVn_t_oc`（全名字无值）
  - level 1: `sweep params_dVn=-100m_t_oc`（dVn 带值，t_oc 仅名）
  - level 2 (leaf): `sweep params_dVn=-100m_t_oc=0.1n`（全带值）
- nested_folder_path = os.path.join(OUTPUT, seg0, seg1, ..., segk)
- 固定参数（dvp）不出现在 folder 名

### 每个 leaf
- copy ocsa.sp + ocsa.netlist
- patch 所有扫描参数 + 固定参数（dvp=0）的 .param 行
- 建 results/ 空目录

### run.sh（每层都写，seen 去重）
- 1272 = 1(root OUTPUT) + 1(level0 共享) + 41(level1) + 1230(leaf) − 1(off-by-one)
  实际 trace 得 1272（assistant 推理有 1273/1272 争议，不影响判分）
- 非叶 run.sh: cd "$(dirname "$0")" + for d in sweep\ params_*/; do (cd "$d" && bash run.sh); done
- 叶 run.sh: mkdir -p results + for f in *.sp; bsub -q fqueue2h finesim -i "$f" -o ./results/

### standalone 脚本
- gen_sweep_<params>.py 写入 OUTPUT/ + 父目录
- compile() 语法校验

### 成功输出
```
dVn: 41 values (-100m to 100m)
t_oc: 30 values (0.1n to 3n)
Total leaf cases: 1230
Done. 1230 leaf folders under OUTPUT/.
run.sh scripts written: 1272
Standalone script: .../gen_sweep_dVn_t_oc.py (syntax OK)
```

## reframe 为便携 produce GOLD
活体依赖：用户 Desktop 路径（带空格）+ LSF/finesim license + 真实 DRAM netlist。
抽内核为便携 produce：
1. 解析 sweep spec 文件（start/stop/step 或固定值；空格容错 "-100 m"→-100m；大小写名映射 .sp）
2. 枚举扫描参数组合（itertools.product）；固定参数单值
3. 建嵌套 folder 树（depth=扫描参数数；segment_name 前k带值）
4. 每 leaf：copy sp+netlist，patch .param 行（正则大小写不敏感，统一单引号），建 results/
5. 每层 run.sh（非叶委托子级，叶级跑 finesim），seen 去重
6. 生成 standalone gen_sweep_<params>.py + compile 校验

与已有 case 区分：AgingSimMatrixProduce(老化矩阵表格)/CfgBatchMeasProduce(批量 meas 配置)/
SmIncludeRewriteProduce(改写已有 .inc 路径行)/MismatchIncTreeInsertProduce(按树位置 INSERT 新 .inc 行)
内核全异——本 case 是 **扫描参数枚举 → 嵌套 folder 树 + .param 行 patch + 多层 run.sh + standalone 再生脚本**。

## case 设计
- task_id: EDA-Eval-DesignFlow-SweepParamsTreeProduce-001
- A: dVn(41)×t_oc(30)=1230 leaf, depth2, fixed dVp=0
- B: dvthcm(5)×t_oc(5)×dVn(5)=125 leaf, depth3, fixed dVp=+40m+vad2=-30m
  - B spec 名大小写与 .sp 不同（DVTHCM/dvn/T_OC vs .sp dvthcm/dVn/t_oc）测大小写映射
  - B depth3 vs A depth2；硬编码 A 在 B 算错 leaf 数+depth
- 13 断言独立重算 B + round-trip A
