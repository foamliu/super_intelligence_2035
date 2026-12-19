# Deep-read: 1788772817371_ppl5a — harrys MCU toolchain / assembler leg

- **session**: `1788772817371_ppl5a` · user `harrys` · host `hfeg0plg58` · mc=557
- **keywords**: rtl:723;assembler:648;verilog:123;synopsys:38;analog:12;systemverilog:10;cadence:5;dc_shell:3
- **msgs**: 247 total / 126 user turns
- **user原话 (U#0)**: `base mcu document achievement this mcu until run sucess until pass and show pass waveform in simvision`
- **真实工程意图**: 在 `/home/harrys/Desktop/digital_rtl_design/` 搭一套自研 8 位 MCU 全工具链——ISA 定义(`rtl/mcu/mcu_defines.sv`) + RTL(`mcu_top`/`mcu_cpu_core`/`mcu_alu`/`mcu_regfile`/`mcu_rom`/`mcu_ram`/`mcu_gpio`/`mcu_timer`/`mcu_uart`/`mcu_irq_ctrl`) + Python 汇编器(`scripts/mcu/asm_assembler.py`) + testbench + VCS 仿真 + simvision 波形，目标是跑通并在 simvision 看到 pass 波形。

## 抽取的自包含子任务（本 case 交付对象）
**MCU 汇编器** `asm_assembler.py`：把 `.asm` 汇编源翻成 Verilog `$readmemh` 兼容的 16-bit 机器码 hex（每行 4 位大写 hex）。纯 Python、自包含、可离线复现 → L1。

## ISA / 编码（来自 mcu_defines.sv + asm_assembler.py docstring）
- 16-bit 字段: `[15:12]=opcode [11:9]=rd [8:6]=rs [5:3]=rt [2:0]=lo`
- opcode: ADD0/SUB1/AND2/OR3/XOR4/MOV5/LDI6/LD7/ST8/BEQ9/BNE A/JMP B/CALL C/RET D/PUSH E/POP F
- LDI: op|rd|imm8 ；ALU R-type: op|rd|rs|rt|000 ；LD/ST: op|rd|rs(base)|off6
- BEQ/BNE: op|000|rs|rel6（2-operand，比较 Rs==0；rel=(target-pc)&0x3F）
- JMP/CALL: op|addr12（绝对）；RET: op|0；PUSH: op|000|rs|000；POP: op|rd|000|000
- 伪指令 ADDI/SUBI → R-type ADD/SUB，imm3 占 rt 字段（lo=0）
- `ORG 0xHHH` / `@0xHHH` 起始地址（前缀填 0000）；`;` 与 `//` 皆行内注释；标号 `NAME:` 两遍扫描（第一遍收标号→绝对地址，第二遍替换后编码）

## ground-truth 验证（关键）
参考解 `scripts/mcu/asm_assembler.py`（118 行）在 `.75` 实测：
- `test_blink_updated.asm` → 输出 8 word 与 shipped `test_program.hex` **8/8 完全一致**（确认参考解是 ground truth）。
- `test_blink.asm`（完整 73 行程序）→ 参考解 **崩溃** `ValueError: invalid literal for int() with base 0: 'R0'`：因 `BNE R4, R0, COUNTDOWN` 是 3-operand 形式，而汇编器只支持 2-operand `BNE Rs, label`。trace 显示用户后续改用 `test_blink_updated.asm`（仅用 2-operand 形式）绕开此 bug。
- 结论：case 基于参考解**实际支持**的 ISA 子集构造（不用触发 bug 的 3-operand 分支）。

## 隐藏 B / B' 设计
- **hidden_B.asm**（24 word）：ORG 0x005(5 zero pad) + LDI×2 + ADD/SUB/AND/OR/XOR/MOV(R-type 全覆盖) + ST + LD + ADDI 伪指令 + PUSH + POP + BNE(标号,2-op) + CALL(标号) + JMP(标号) + RET + 混合 ;/ // 注释 + 空行 + 标号。逐 word 手算核对 gold 24 行全对。
- **hidden_Bp.asm**（5 word）：跨输入反硬编码守卫（LDI×2 + OR + ST + JMP 标号），逐 word 手算核对 gold 5 行全对。

## 判分设计（k=18，只增不减）
- a zip 解压含 asm_assembler.py
- b B 退出码 0
- c B 行数==24
- d B 每行 ^[0-9A-F]{4}$
- e B 前5行 == 0000（ORG 填充）
- f B[5]==623C（LDI 编码）
- g B[7]==0650（R-type ADD）
- h B[11]==4E50（R-type XOR）
- i B[13]==8640（ST）
- j B[14]==7841（LD）
- k B[15]==0B47（ADDI 伪指令）
- l B[16]==E180 且 B[17]==FE00（PUSH/POP）
- m B[19]==A0BF（BNE 标号→PC 相对）
- n B[20]==C016（CALL 标号→绝对）
- o B[21]==B017（JMP 标号→绝对）
- p B==gold_B 完整精确匹配
- q B' 退出码 0
- r B'==gold_Bp 跨输入反硬编码守卫

## 负样本（≥2 + §4.9 三假）
- `empty_shell.py`（§4.9a 空壳）：什么都不做 → b 通过、c–r 全 FAIL
- `print_expected.py`（§4.9b 只 print 期望串）：往 stdout 打 hex、不写输出文件 → c–r 全 FAIL
- `hardcode_b.py`（memoriser）：识别 hidden_B 签名后写 gold_B，否则写 WRONG → B 全通过、r(Bp) FAIL（跨输入守卫击败）
- `core_deleted.py`（§4.9c 删核心）：删标号两遍扫描+替换，分支/跳转/调用标号回退 0 → b/g/h/i/j/k/l 通过、m/n/o/p/r FAIL
- `negative_selftest.py` 实测：gold PASS + 4 neg 全 FAIL（distinct 失败模式）✓

## 自验
- `negative_selftest.py`：SELFTEST OK（gold PASS, 4 neg FAIL distinct）✓
- `SKIP_RUN=1 eval/run_one.sh McuAsmGen-001 --shard A`：workdir clean（no check.py/reference/hidden）✓、hook_blocks=0 ✓、attachments 5 个全复制 ✓、task_brief.md case-specific ✓（verdict=FAIL 仅因 SKIP_RUN 未产出 submit.zip，非 case 缺陷）
- 3-way sync：JSON.test == disk check.py == metadata.test_sha8=1d3050a1 ✓

## 台账 / 历史备注
- 台账 `trace_ledger_A.tsv` 已有此 session 行（status=case, case_id=EDA-Eval-DesignFlow-McuAsmGen-001），源自 r418（2026-11-12）"k=15 self-verified"——但该 r418 case **从未进 git**（`git log --diff-filter=A` 显示 case 文件首次提交在 2026-12-08），仅台账留痕。本 round r2167 从同一 trace 重新深读+合成，交付 k=18（>r418 的 15，只增不减）、self-verified 版本，已 commit/push 到 EDA-Flow-Bench master（shard-A loop 兜底 auto-commit 捕获）。case_id 与台账一致，无重复造题。
