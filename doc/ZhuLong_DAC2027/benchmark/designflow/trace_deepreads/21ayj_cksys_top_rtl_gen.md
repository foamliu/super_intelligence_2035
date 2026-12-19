# 深读笔记 · 1796031793886_21ayj · cksys_top RTL 生成

## trace 锚点
- session: `1796031793886_21ayj` (hfeg0pkn005, e0021050, mc=119, 141 msgs, 526KB)
- 已 claim r2106 (shard A, digital)
- 关键词 top: verilog:1233 / netlist:1161 / cmos:157 / schematic:56 / waveview:46 / cadence:41 / pyaether / synopsys:33 / rtl:305 / systemverilog:24 / synthesis:2

## 用户原话（trace-faithful）
> `<user_input mode="act">我需要你基于目录下的两个SPEC文件生成RTL代码，可以使用spec2rlt这个subagent</user_input>`

工作目录：`/home/e0021050/project/asic`
两个 SPEC 文件：
1. `cksys_top_spec_v2.2_full.html` — 权威设计规格（CKSYS_TOP 时钟系统 IP，132k chars，含 module hierarchy / port list / gf_clkmux FSM / ckdiv / ckgen 34-mux cluster / ck_mon / freqmeter / cksys_reg APB / CDC / DFT/OCC / SDC / SW prog guide / DV plan）
2. `CKMUX.xlsx` — E-SafeNet DRM 加密（`E-SafeNet...LOCK` 头），程序不可读；trace 里 agent 据此声明以 HTML spec 为唯一来源

## agent 真实工具链（关键：原 trace 真跑 VCS）
- `list_allowed_files` / `read_files` 读 spec
- `editor` 写 Python 提取脚本 `extract_specs.py` → 产 `spec_cksys_top.txt`（HTML→纯文本）
- `editor` 逐个写 Verilog leaf 模块；`editor` 写 `gen_ckgen.py` 生成 `ckgen.v`（34 个 gf_clkmux 实例，per-mux source ordering）
- `editor` 写 `compile_check.py` → **真 VCS 编译**（`/apps/synopsys/SRB/vcs`，VCS 可用）
- `editor` 写 `gen_tb.py` → `tb_cksys.v` + `run_sim.py` → **真 VCS 仿真** smoke test
- 修 3 个 VCS 编译错（ack 引用先于声明 / `mainpll5_d8_ck`→`mainpll5_d8` / 重复 `_pre` wire）
- 重写 `freqmeter.v`（原采样 aliasing fast clock → 改 m_ck 域自计数 + g_ck 窗口）
- 最终：VCS compile 0 error + sim PASS（STA0 poll 0 / CFG readback / freqmeter ratio=6.66 准确）

## 交付件（reference 解，位于 hfeg0pkn005:/home/e0021050/project/asic/rtl/）
| 文件 | 大小 | 内容 |
|---|---|---|
| gf_clkmux.v | 6.2KB | glitch-free clock mux（FSM + 2-FF CDC handshake + OCC/scan） |
| ckdiv.v | 3.0KB | 可编程分频器（div 2..32, 50% duty） |
| ckdiv_dN.v | 1.4KB | 二进制计数分频（/2,/4,/8,/16,/32 taps） |
| dtc_ckbuf_ckcg.v | 778B | buffer/gate 行为模型 |
| mon_ckdiv.v | 1.2KB | 监控分频（/1,2,4,8,16,32,64,128） |
| ck_mon.v | 1.2KB | 4 通道时钟监控 |
| ck_sel.v | 1.0KB | 监控时钟 mux（4 out × N=41 src, 6-bit sel） |
| freqmeter.v | 4.6KB | 频率测量（g_ck 窗口 + m_ck 域计数，M.freq=G.freq*m_cy/g_cy） |
| ckgen.v | 19.4KB | 34 gf_clkmux 实例（gen_ckgen.py 生成） |
| cksys_reg.v | 6.7KB | APB-lite 寄存器块 |
| cksys_top.v | 19.2KB | 顶层集成 |
| README.md | 3.0KB | 文件清单 + 编译/仿真说明 |
| gen_ckgen.py | - | ckgen.v 生成器（per-mux source ordering 数据） |
| compile_check.py / run_sim.py / gen_tb.py | - | VCS 编译/仿真驱动 |

## case 设计计划（下轮合成 · EDA-Eval-DesignFlow-CksysTopRtlGen-001）
- **domain**: digital
- **judge_layers**: [L0, L1, L2.live]（L2.live = VCS 真编译 + sim）
- **deliverable**: `outputs/submit.zip`（含全部 .v 文件 + 可选 gen_*.py）
- **prompt（A 档 trace-faithful）**：保留用户原话 + 场景叙述（e0021050/project/asic 两个 SPEC）+ 附件指引（"附件 `spec_cksys_top.txt` 是 HTML spec 的纯文本提取；`CKMUX.xlsx` 经 E-SafeNet 加密不可读，以 spec 文本为唯一来源"）
- **attachments（A 输入，SUT 可见）**：`spec_cksys_top.txt`（132k chars，从 hfeg0pkn005 抓取）+ `CKMUX.xlsx`（原加密文件，证不可读）+ `gen_ckgen.py` 参考生成器（A 配置：34 mux 当前 source ordering）
- **hidden B（不进 SUT 沙箱）**：`spec_cksys_top_B.txt`（变体：改若干 mux source ordering + divider ratio + freqmeter 参数；规模/取值与 A 不同，非换文件名）+ `gen_ckgen_B.py`（B 配置）+ `expected_modules_B.txt`
- **check_static（≥8 独立条件，在 B 上验）**：
  1. zip 内 ≥11 个 .v 文件齐全（gf_clkmux/ckdiv/ckdiv_dN/dtc_ckbuf_ckcg/mon_ckdiv/ck_mon/ck_sel/freqmeter/ckgen/cksys_reg/cksys_top）
  2. cksys_top.v 含 module cksys_top 且实例化 ckgen/cksys_reg/ck_mon/freqmeter
  3. gf_clkmux.v 含 FSM（IDLE/REQ/ACK/SWITCH 状态）+ 2-FF CDC 同步
  4. ckdiv.v 可编程分频（DIV 参数 2..32）+ 50% duty（odd 用 posedge+negedge 重叠）
  5. freqmeter.v 含 m_ck 域自计数 + g_ck 窗口（非 g_ck 采样 m_ck 的 aliasing 错实现）
  6. cksys_reg.v APB-lite（PSEL/PENABLE/PWRITE/PREADY/PRDATA）+ 寄存器地址映射
  7. ckgen.v 实例数 == 34（B 配置）且 per-mux source 列表与 gen_ckgen_B.py 一致（反硬编码 A）
  8. ck_sel.v 4 输出 × 6-bit sel + ck_mon.v 4 通道
  9. 反硬编码：B 专属 divider ratio / mux source 出现，A 字面量缺席
- **check_live（VCS 真编译+sim，.75 vcs 可用 r2093/r2094 已证）**：
  - 候选 .v 文件 → VCS compile（B 配置）rc==0 无 Error
  - 候选 + JUDGE TB（B 变体 smoke）→ simv 跑出 PASS 标志 / freqmeter ratio 在期望区间
  - env-skip on VCS missing（通病 E）
- **negative（≥2 错解 + selftest 全 FAIL）**：empty_shell / print_only / freqmeter_aliasing_bug（g_ck 采样 m_ck 的错误实现，过静态 cond 5 但 VCS sim ratio 错）
- **test_rationale**：`k 条断言：①…`（k = static conds + live conds ≥ 12）
- **通病自查**：通病 A（真 VCS 降级→恢复 L2.live）✅；通病 B（subprocess cwd abspath）✅；通病 C（HERE 定位）✅；通病 D（AssertionError 非 RuntimeError）✅；通病 E（VCS missing env-skip）✅
- **资产抓取**：下轮从 hfeg0pkn005 scp `spec_cksys_top.txt` + 全部 .v + gen_*.py + compile_check.py 到本地 assets/reference

## 为何本轮未合成（DEBT）
trace 任务规模大：spec 132k chars + 12 个 .v 文件 + VCS 编译/sim 自验链路。一轮内做完 case JSON + assets + hidden B 变体 + reference + negative + check.py + .75 VCS 端到端自验，超出单轮 40min 预算。先 claim + 深读 + 设计计划落盘，下轮按本计划合成交付。
