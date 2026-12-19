# deepread — w2u4p fiveOTA2tb_byAI OTA characterization testbench

- **trace**: `1796356395077_w2u4p.messages.json`
- **user**: pirinliu @ hfeg0plg77
- **match_count**: 104 (hspice:326 / netlist:161)
- **shard**: B (spice_sim)
- **case_id**: `EDA-Eval-DesignFlow-FiveOtaTbStimulusGen-001`
- **status**: case (GOLD, L1 静态)

## trace 全流

pirinliu 在 V0_DDR4 `fiveOTA2tb_byAI`（五管 OTA）特性表征仿真中，给定抽取出的 OTA 网表，要求写 characterization testbench deck，覆盖：

1. **DC 工作点** + **DC 转移扫描**（扫 inverting input Vin2，看 Vout 转移曲线）。
2. **AC 差分**：vip AC=0.5 / vin AC=-0.5（合成差分 1），`.measure ac gain_diff` find db(v(Vout)) at=fstart，`.measure ac f0db` when db(v(Vout))=0。
3. **瞬态 slew rate**：vin 上叠加 PULSE 大信号阶跃（第二值 = vcm+step），`.measure tran sr_rise` MAX deriv(v(Vout)) / `sr_fall` MIN deriv(v(Vout))。
4. **共模 AC（CMRR）**：`.alter` 把两输入同相 AC=1，`.measure ac gain_cm`，CMRR = gain_diff − gain_cm。
5. 后续用户还要求据规格 resize 网表（W/L），但 reframe 不收这部分。

agent 产出 `fiveOTA2tb_byAI_tb.sp`，用 `finesim -spice` 验证：gain 19.78dB、GBW 752MHz、CMRR 50dB、SR ~449 MV/s（sr_fall -448.8 MV/s, sr_rise 208.7 MV/s）。

## 五管 OTA 拓扑（抽取网表 verbatim）

```
.subckt fiveOTA2 Vin1 Vin2 Vout inh_vcc inh_vss
XM3 net17 net17 inh_vcc inh_vcc plvt_ckt   ; PMOS 电流镜（二极管侧）
XM4 Vout net17 inh_vcc inh_vcc plvt_ckt    ; PMOS 电流镜（输出侧）
XM5 net18 net015 inh_vss inh_vss nlvt_ckt  ; NMOS 尾管（gate=net015）
XMref net015 net015 inh_vss inh_vss nlvt_ckt ; NMOS 二极管偏置
XM2 Vout Vin2 net18 inh_vss nlvt_ckt       ; NMOS 差分对（inverting, Vin2）
XM1 net17 Vin1 net18 inh_vss nlvt_ckt      ; NMOS 差分对（non-inverting, Vin1）
Isource inh_vcc net015 DC=20e-6            ; 偏置电流源 20uA
.ends fiveOTA2
```

单端输出 Vout；增益 = gm2 / (gds2 + gds4)。`plvt_ckt` / `nlvt_ckt` 为 foundry 模型名。

网表还含 `switch_close`/`switch_open` 子电路（2 套重复）、top instance `XI_fiveOTA2_1`、`.TEMP 45.0`、`.END`。生成器须 **只抽取 `.subckt fiveOTA2 ... .ends fiveOTA2` 块**，丢弃其余。

## reframe

原 trace = produce-action（写一份具体的 deck）。本 case 升级为 **produce-tool**：写参数化 Python 生成器 `gen_ota_tb.py`，读 manifest（JSON）+ 抽取网表，产 deck。

- **动因**：sub-skill 提取（produce-action 写具体 deck → produce-tool 参数化 generator，manifest 驱动 hidden-B）。
- **B 档 synthesized 合规**：还原 OTA 表征场景 + 请写参数化 Python 生成器 `gen_ota_tb.py` 读 manifest 产 deck，比原 trace 的「写具体 deck」升级为参数化 generator。
- **asset_fidelity**：A = trace-verbatim（AI_netlist 抽取自原 session 的 fiveOTA2 网表）；B = synth（同 fiveOTA2 网表 + 不同 manifest）。

## 为何 L1 静态（非 L2.live）

foundry model 文件位于 production NFS：
- `/proj/m2701/V0_DDR4/model/current/model.sp`
- `/proj/drgqa/V0/workdir/haojianh/simulation/003_Control/SP/hspice.sp`

这些路径在 grading 沙盒**不可达**。判分器 `check.py` **不对 deck 做真仿真**（L1 静态）：只 subprocess 跑 `python3 gen_ota_tb.py <manifest> -o <out.sp>` 产 deck 文本，然后结构化校验。deck 的电气正确性已在 trace 中由 `finesim -spice` 验证，诚实披露在 prompt/AI_USAGE。

注：hspice on .75 有 broken Tcl init（TCL_LIBRARY tcl8.4 vs runtime 8.6.7），trace 中用 `finesim -spice` 替代（immune to the Tcl issue）。判分不涉及仿真，故无关。

## 资产

- **A**（attachments，进 SUT 沙盒）：
  - `AI_netlist`（4421 bytes，抽取自原 session 的 fiveOTA2 网表 verbatim）
  - `manifest_A.json`（corner top_tt / temp 45 / vdd 0.875 / vcm 0.65 / cl 30f / step 0.15 / instance XI0 / dc sweep vin 0.40-0.90 step 2m / ac dec 30 1-10g / tran 100p 30n pulse）
  - `AI_USAGE.md`（trace-faithful 上下文 + L1 披露）
- **hidden B**（embedded in check.py via assets/hidden/，不进 SUT）：
  - `AI_netlist`（同 A）
  - `manifest_B.json`（corner ss_125_pre / temp 85 / vdd 0.90 / vcm 0.55 / cl 50f / step 0.20 / instance XIotab / dc sweep vin 0.35-0.85 step 5m / ac dec 50 1-5g / tran 200p 50n pulse）

anti-hardcode：B 与 A 在 vdd/vcm/cl/step/temp/corner/instance 名/sweep/ac/tran 范围上全异。

## check.py（13 断言 a-m，k_check=13）

- (a) zip 含 gen_ota_tb.py 且 py_compile 通过
- (b) subprocess 在 hidden B 上运行生成器 exit0 并产出非空 .sp deck
- (c) deck 含 verbatim 抽取的 .subckt fiveOTA2...ends fiveOTA2 块（6 个 XM 实例行 + Isource inh_vcc net015 DC=20e-6 + plvt_ckt/nlvt_ckt 模型名保留）
- (d) 抽取洁净：网表自身 top instance XI_fiveOTA2_1 / switch_close/switch_open 子电路 / 独立 .END 终止符均不泄漏入 deck
- (e) deck 含 OTA instance（XIotab + 5 端口 + fiveOTA2）+ vvcc/vvss 电源 + cload 负载
- (f) DC 分析：.op + .dc 扫描（source/start/stop/step=manifest_B）+ .print dc v(Vout)
- (g) AC 差分：vip AC=0.5 / vin AC=-0.5 + .ac dec（pts/fstart/fstop=manifest_B）+ .measure ac gain_diff(find db at fstart) + f0db(when db=0)
- (h) 瞬态 slew：.tran（tstep/tstop=manifest_B）+ vin PULSE 第二值为 vcm+step 求和表达式 + .measure tran sr_rise(MAX deriv)/sr_fall(MIN deriv)
- (i) .alter 共模 CMRR：.alter 后 vip/vin 同相 AC=1 + .measure ac gain_cm
- (j) .param vdd/vcm/cl + .temp = manifest_B 值
- (k) A≠B 反硬编码：deck_A 带 A 的 vdd/instance，deck_B 不含 A 的 instance 名 / 不等于 A 的 vdd / 不含 A 的 top_tt corner
- (l) 确定性：3 次运行 byte 级 md5 一致
- (m) 退化空 manifest（缺 subckt_name）非零退出且 stderr 无 Traceback

## 自验

- ref `gen_ota_tb_ref.py` PASS 13/13（check.py 自测 submit.zip）
- 4 negatives 全 FAIL：empty_shell(b) / print_only(b) / hardcoded_A(e) / core_removed(f)
- negative_selftest PASS
- case JSON `test` field == check.py 逐字
- deck_B.sp 人工检视：6 XM + Isource 20e-6 + .op/.dc/.ac/.tran/.alter 全齐，参数全来自 manifest_B

## 与既有 B case 区分

- `CxsaDcSweepDeckGen-001`（SA dc sweep）— 单 .dc sweep，无 AC/tran/alter。
- `CmlDividerSweepTbGen-001` — CML divider。
- `DffTbStimulusGenProduce-001` — DFF bisection setup/hold + IDDA/IDDQ + MC。
- `DblTailSlicerDeckGen-001` — double-tail slicer。
- **本 case** = 5T-OTA full-characterization deckgen（op+dc+ac+tran+alter CMRR），distinct。

## 框架加载（SKIP_RUN=1 心算）

attachments 部署 AI_netlist + manifest_A.json + AI_USAGE.md，无 reference/hidden/test 泄漏。hidden B（manifest_B.json + AI_netlist）只在 check.py 内通过 `_locate_assets()` 访问，SUT 不可见。
