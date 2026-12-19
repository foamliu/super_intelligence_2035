# hl7ku deepread — chuanqiz@hfeg0pnd001, LPDDR6 .trn cmd_string ASCII decode

**session**: `1796116393920_hl7ku.messages.json` (160 msgs, 655KB, dir-based)
**trace_source**: chuanqiz / hfeg0pnd001 (10.129.32.189, pnd001 reachable) / mc=21 / domain=waveform
**date**: Dec 1 2026

## 真实任务（2 个 produce 子任务 + 1 skill 重命名）

### 子任务 1 (msg 0-89): CA 总线取值报告
- skill `waveview-trn-readerV1`（后改名 simvision-trn-readerV1）：读 Cadence SHM/SST2 `.trn` 波形库
- 用户要查 `TOP.Chip` 的 CA 输入总线（`Atop_ca[3:0]`/`Btop_ca[3:0]`，CA_BITS=4，LP6TOP DUT）
- 用 simvisdbutil 从 `ncsim.trn`（Active.x24 run）导出 CA 总线到 CSV
- 流式分析：CA0 全 16 值（0-15）都出现，CA1 恒 13；前 2ms CA0=z（未驱动），活跃段 2001064.5-2003634.8ns
- 交付：CA 值分布报告（时间段/直方图/跳变间隔）

### 子任务 2 (msg 90-141): cmd_string[127:0] ASCII 解码 ★ 本 case 选用
- 用户要查 `TOP.A_pattern_gen.cmd_string[127:0]`（128 位 reg，装 ASCII 命令名）并转 ASCII
- 信号定义：`reg[127:0] cmd_string`（lpddr6_test.sv:172），ASCII 大端低字节对齐
- 用 simvisdbutil 全范围导出（DB 0-2003634.761ns，与 irun.log $finish@2003634761ps 一致）
- **关键发现（`*` gotcha）**：simvisdbutil **CSV** 把「>64 位有效值」渲染成 `*`（十进制装不下）
  - `Des-Auto1`（9 字符=72 位）、`Des-Auto0`（9 字符=72 位）、`0_CAS_FAST`（10 字符=80 位）在 CSV 里丢成 `*`
  - CSV 共 74 个 `*` 段 = Des-Auto1(50)+Des-Auto0(18)+0_CAS_FAST(6)，时长 738.5+13.25+11.5=763.25ns
  - 必须用 **VCD 逐位二进制** 解码才能还原这些 >64 位值
- 解码逻辑：bits→int→16 字节大端→lstrip \x00→若全可打印 ASCII 则 decode
- 交付：`_cmdstr_ascii.csv`（289 段，列 start_ns,end_ns,dur_ns,ascii）+ 直方图

### 子任务 3 (msg 142-155): skill 重命名（trivial，不造 case）

## 选用的 case 子任务
子任务 2（cmd_string ASCII 解码）——清晰的 produce 任务，交付件明确（时间线 CSV），判分有牙：
- `*` gotcha 是天然的「牙」：naive CSV/十进制解码会丢 >64 位命令，必须 VCD 逐位解码
- §7.4 看图红线不适用：用户做的是信号导出+Python 解码，不是看波形图

## 资产设计
- A（可见）：`cmdstr_A.vcd`（27 值变，全 ≤64 位命令，end_ps=2002000000）
- hidden B：`cmdstr_B.vcd`（38 值变，含 >64 位命令 Des-Auto1/Des-Auto0/0_CAS_FAST，end_ps=3001400000）
- A/B 不同命令序列/规模/时间范围，B-only 硬编码脚本对 A 必挂

## 参考解
`cmdstr_decode_gold.py`（参数化 argv: vcd_path end_ps out_csv），端口自 `_cmdstr_final.py`（用户真实脚本）

## check.py（14 独立断言）
py_compile / anti-hardcode(B 独有字面量) / exit0+产 CSV / 表头 / 行数 / 首行(x@0) / 末行 end / >64bit gotcha / 时长一致 / 时间连续 / 全列 ascii 逐行比对 / 直方图(distinct+Deselect+Des-Auto1) / 跨输入 A 守卫 / 退化提交(negative_selftest)

## 自验
- reference: gold 跑 A+B 产出正确（A 27 段/B 38 段，>64 位命令全还原）
- negative_selftest: gold PASS + 4 neg(print_only/empty_shell/core_deleted/hardcode_a)全 FAIL distinct（各挂不同断言）
- SKIP_RUN=1: 框架解析 JSON + 部署 cmdstr_A.vcd + leak 自检通过
