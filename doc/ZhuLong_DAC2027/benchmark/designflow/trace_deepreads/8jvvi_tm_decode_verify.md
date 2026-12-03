# deepread 8jvvi — daiweilu LPDDR5 testmode decode netlist trace

**session**: 1796029035846_8jvvi.messages.json
**user/host**: daiweilu @ hfeg0pkn003
**mc**: 219 (netlist:363;verilog:280;cmos:94;schematic:38;analog:29;transistor:13;systemverilog:3)
**domain**: schematic_netlist (D-pure)
**trace size**: messages.json 1.1MB, 320 msgs

## 用户身份与真实任务
daiweilu 是 DDGOA 项目 LPDDR5 memory 验证工程师。本 session 做 CM (chip-mode) testmode 信号的静态网表追踪+验证：
- 对 `cm0_ts_RingOscCP90Sel[3:0]` / `cm1_ts_AdjCsl1stPls[1:0]` / `cm1_ts_RdColFst[1:0]` 等 testmode 选择信号
- 在 Verilog 网表里找 `case` decode 块提取 code→输出映射
- 查 `TM_parameters.v` 的 `TM_` 地址宏 + `OP_` bit 编码
- 找按 BG 扇出的 `cm*_ta_*_BG<n>` 派发信号
- 写验证 pattern (`TM_*.v`) 扫 00-11 共 4 档 margin
- debug `TrimDlyg0or2s2mxiPF_long` 延时 cell 的 X 传播 (`mxi2PFx1` pass-transistor mux 动态节点伪 X)

## 取用的核心意图（reframe）
「testmode decode 表校验」：给定网表 + spec，解析 case 块提 code_to_output、与 spec 比对报 mismatch、找 dispatch 扇出、校验 TM 地址宏。生产网表 (`/rundata/ddgoa/V0/simdir/verilog/daiweilu/verilog.lpddr5.ddgoa.1119/netlist/`) 不可达 → 提供裁剪好的网表片段 + spec JSON，SUT 产纯标准库 `tm_decode_verify.py`。

## case
- **task_id**: EDA-Eval-DesignFlow-TmDecodeVerifyProduce-001
- A: netlist_A.v (3 testmode: RingOscCP90Sel 4-bit / AdjCsl1stPls 2-bit / RdColFst 2-bit) + spec_A.json
- hidden B: netlist_B.v (3 不同信号: DqDlyTrimSel 3-bit 稀疏 / VintReadSel 2-bit 故意 mismatch / CrackMonEn 1-bit) + spec_B.json
- 16 独立断言，独立 oracle 从 B 重算；3 neg (empty_shell/hardcode_a/spec_only) 全 FAIL；negative_selftest gold PASS
- 牙齿: B 信号/code/输出全异 + B2 故意 spec↔网表不一致须如实报 mismatch + 反硬编码 A token + 3-seed 顺序无关确定性
