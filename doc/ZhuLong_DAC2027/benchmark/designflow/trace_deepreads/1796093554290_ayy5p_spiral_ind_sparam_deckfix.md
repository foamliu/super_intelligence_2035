> ⚠️ **CROSS-SHARD COLLISION — B-OWNED (2026-12-02 r2033 复盘)**
> 该 trace `ayy5p` (ze1xu, characterization) 属于 **B shard 域**（spice_sim/characterization），
> **B shard 已于 r1695 claim + 建成 case** `EDA-Eval-DesignFlow-SparamIndDeckFixProduce-001`
> （commit 28f0ee0da，B 台账已记 case）。本 D agent 在 r2033 误做冗余 deepread（未先查 B 台账），
> 险些在 cases/D/ 落同名 case 触发 cross-shard task_id 碰撞。r2033 已删除 D 侧误建 case JSON，
> **保留本 deepread 仅作笔记，D 不再追此 trace**。教训：deepread 前必须先 `grep <sid> trace_ledger_{A,B,C,D}.tsv`
> 确认归属，characterization/layout_virtuoso 等 domain 不属 D（D=analog_context/schematic_netlist/waveform）。

# deepread: 1796093554290_ayy5p (ze1xu @ hfeg0pkn003) — spiral inductor 2-port S-param DBC deck fix-and-run

**session**: `1796093554290_ayy5p.messages.json` · ze1xu @ hfeg0pkn003 · mc=212
**keywords**: cmos:659 / netlist:40 / schematic:23 / hspice:22 / waveview:10 / lvs:6 / analog:6 (spice_kw=212)
**size**: 898 KB / 224 msgs / 1 real user input (single big prompt) · agent=lead
**domain**: characterization (spiral inductor S-parameter)
**case**: EDA-Eval-DesignFlow-SparamIndDeckFixProduce-001 (judge_layers=[L0,L1], LIVE-NA)

## 用户真实意图

ze1xu 在 lacaa V0 DBC 工艺做 spiral inductor 2-port S-parameter characterization。
用户一次性贴了一版完整 HSPICE deck（`.ac lin 1001 10meg 100g` + `.lin` + P-element
端口 + `.print ac s11/s21/s12/s22` + `.print ac z11 z12 z21 z22` + 一堆 `.meas` 算
差分 L/Q/SRF/peakQ/spot inductance），原话「**帮我修改这个网表并且跑通**」。

deck 用了 subcircuit `XXsingle_ind`（PDK 里不存在），且 `.meas` 语法多处错误，导致
hspice 一直 abort。agent 迭代 220+ msg 调试，最终识别 7 个独立 bug 并修通。

## 核心 gotcha（agent 在 trace 里亲抓的 7 个 HSPICE bug，造题显性化）

### G1 — 错误 subcircuit 名（A[33]/A[49]）
`xind p1 p2 XXsingle_ind` — `XXsingle_ind` 在 PDK 里**根本不存在**。model library
实际有的是 `ind_450ph_2t_dbc`（450pH 2-turn spiral inductor，定义在 `ind/ind_dbc.mdl`）。
必须查 model catalog 找正确名替换。朴素「原样跑」必 abort（subcircuit not found，
circuit 0 nodes）。

### G2 — `.meas ... cross` 非法语法（A[81]）
`.meas ac srf cross zdiff_im val=0 fall=1` — `cross` 不是 HSPICE `.meas` 的合法动词。
正确做法是删除该行，SRF 改在后处理 Python 里算（Im(Zdiff) 过零点）。

### G3 — `.meas max/min/when/find` 引用 param 派生量（A[167]）
`.meas ac qmax max qeff` / `fqmax when qeff=qmax` / `s11min min db(s11)` /
`fs11min when db(s11)=s11min` / `l_1g find leff when freq=1g` — HSPICE 不能对
`.meas ... param='...'` 派生量再施加 `max/min/when/find`。这些行全部 abort。
正确做法：全部删除，L/Q/SRF/peakQ/spotL 改在后处理 Python 里算。
**注意**：`l_<tag> find leff when freq=<f>` 行编码了用户要的 spot 频率，必须先
parse 出来带到后处理。

### G4 — `.meas param='re()()()'` 不支持 re()/im()（A[99]/A[111]）
`.meas ac zdiff_re param='re(z11-z12-z21+z22)'` / `zdiff_im param='im(...)'` —
HSPICE 在 `.meas param='...'` 表达式里**不认 `re()`/`im()`**（也不认
`real()`/`imag()`）。这些行 abort。正确做法：删除，改用 `.print ac z11(r) z11(i)`
打印 RI 格式 Z 参数，后处理里算复数差分。

### G5 — `POST=2` binary 无 ASCII 表（A[185]/A[191]）
`.option ... POST=2` 让 HSPICE 输出 binary 波形文件，**.lis 里 ASCII 表格全没了**，
后处理没法 parse。正确做法：`POST=2`→`POST=0`（ASCII tabular output）。

### G6 — `.print ac z11 z12 z21 z22` 只出 magnitude（A[211]/A[215]）
`.print ac z11 z12 z21 z22` 默认只输出 magnitude，没法算复数差分阻抗。正确做法：
替换成 4 条 RI 格式打印 `.print ac z11(r) z11(i)` / `z12(r) z12(i)` /
`z21(r) z21(i)` / `z22(r) z22(i)`。

### G7 — `.lib` 相对路径需 cd model dir（A[109]/A[111]）
`model.lib` 内部用 `./model_setup_dbc.lib` 这种**相对路径**，HSPICE 从 **cwd**
解析（不从网表文件路径）。若不 cd 到 model 的 hspice 目录就跑，subcircuit 加载
失败（circuit 0 nodes）。正确做法：`run_hspice.sh` 里先 `cd $MODEL_HSPICE_DIR`
再 `hspice -i <deck>`。

## 判可移植性
原 deliverable 依赖 `/proj/lacaa/...` model lib + hspice binary + PDK，SUT 沙盒
无权访问。**可移植抽象** = 纯 Python「deck 修正器 + 运行脚本生成器 + .lis
后处理器」：输入 broken deck + model catalog + sample .lis（解析模型预生成），
做 7 个 fix，产出 corrected deck + run_hspice.sh（cd model dir）+ post_process.py
（parse 4 张 Z 表 → Zdiff = Z11-Z12-Z21+Z22 → Leff/Qeff/SRF/peakQ/spotL），并在
sample lis 上跑出 report.json。无 EDA binary 依赖。L1 纯 stdlib，judge=[L0,L1]。

## 与既有 case 区分
- DBCDeckSuiteGen-001 = DBC deck 套件生成（不同内核：从 spec 生成 deck，非修 bug）
- HspiceSparamSubmit-001 = hspice S-param 提交脚本（不同内核：submit 流程，非 deck 修正）
- FineSimMeasureDeckGenProduce = 从 .mt0 spec 生成 measure deck（不同算法/数据源）
- AcPhaseDerivCompleteProduce = AC deck 就地补 meas（不同：补 meas 非 7-bug 修正）
全无「spiral inductor S-param deck 7-bug fix + .lis Z-table parse → L/Q/SRF」类 case。

## 造题交付
- CID: EDA-Eval-DesignFlow-SparamIndDeckFixProduce-001
- A: broken deck (XXsingle_ind, 10meg-100g, spot 1G/2G/5G/10G) + catalog (ind_450ph_2t_dbc default) + sample_lis_A (L=0.45nH R=0.5Ω C=20fF, SRF≈52.94G, peakQ≈115@30G)
- B: broken deck (YYcoil_ind, 1meg-50g, spot 0.5G/2G/8G/16G) + catalog (ind_620ph_1t_dbc default) + sample_lis_B (L=0.62nH R=0.8Ω C=35fF, SRF≈35.77G, peakQ≈64@20G)
- 17 断言 (①extract ②deck 非空 ③G1 ④G2 ⑤G3 ⑥G4 ⑦G5 ⑧G6 ⑨G7 ⑩post_process ⑪A spotL ⑫A peakQ ⑬A srf ⑭B 全 ⑮A≠B ⑯反硬编码 ⑰反空壳)
- 4 neg 4-distinct: empty→② / print_only→③(G1) / core_removed→⑪(Z11 vs Zdiff) / hardcode_a→⑭(B spot missing)
- 自验全绿: ref 17/17 PASS + neg ALL_FAIL 4-distinct + SKIP_RUN infra_fail=0 hook_blocks=0 workdir clean
- gold 由解析模型 (R+jwL)//(1/jwC) 独立重算，SUT 从 .lis 文本 parse → 强 teeth
