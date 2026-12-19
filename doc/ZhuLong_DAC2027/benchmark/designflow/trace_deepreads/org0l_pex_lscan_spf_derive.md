# Deepread: org0l — post-layout PEX L-scan SPF variant derive

- session: `1796199136773_org0l`
- user: curryxu @ hfhds201 (hfhds201-local, readable after r1846 NFS purge of remote hosts)
- match_count: 306 (spice_sim domain, pex:218 / hspice:188)
- trace file: `/home/curryxu/.cline/data/sessions/1796199136773_org0l/1796199136773_org0l.messages.json`
  (1.85 MB, 166 msgs, **single JSON object** — not JSONL; parse with `json.load` whole file)
- case produced: `EDA-Eval-DesignFlow-SpfLvariantDeriverProduce-001` (shard B, spice_sim, L1)
- ledger status: `case` (r1847)

## 用户真实意图（原话内核）

curryxu 在做 stdcell inverter `invGFx1` 的 post-layout PEX L-scan stimulus。StarRC 抽出
DSPF 寄生网表（`l30n.spf` 等，RCC corner TYP_25），含 2 个 MOS device card（NMOS
`nrvt_ckt` / PMOS `prvt_ckt`，`L=0.04u`）和一整套寄生 R/C 网络。用户要求 agent 派生 SPF
L 变体（`L=0.04u → 0.03u / 0.035u`），**只改 device-card 的 `L=`，寄生 RC 网络一字不动**
（RC 是针对原始 layout 抽的，L-scan 不重抽），每个 L 点导出一份新 `.spf`，原文件不修改。

## trace 关键产物 / 工具链

- 输入 DSPF：`/home/curryxu/agentdir/degnt/V0_CMOS/stdcell_inv_analysis/postsim/` 下的
  `invGFx1.spf.TYP_25_RCC`（生产路径，沙箱不可读）+ 派生 `invGFx1_l30n.spf.TYP_25_RCC` /
  `invGFx1_l35n.spf.TYP_25_RCC`。
- agent 产出脚本对 SPF 做文本派生：复制全文 → 加 `* [DERIVED]` 注释头 → 把 Instance
  Section 后 device card 行的 `L=0.04u` 替换成目标 L → 寄生 R/C 与 `.SUBCKT`/`.ENDS`/
  `*|NET`/`*|I`/`*|P` 逐字保留 → 写新文件。
- 派生 `l30n.spf` 经核对：113... 实为 134 个寄生 R/C 元素与原文件一致，仅 device card L 改。

## reframe（为何抽这个 kernel）

核心 judgeable kernel = `make_spf_lvar.py`：**config 驱动的 SPF L-variant 派生器**
（读 `config.json{spf_file + variants[{suffix,L,output}]}`，自动探测原 device card L=，
每变体复制全文 + 加 DERIVED 头 + 替换 device card L，寄生 RC 逐字保留，原文件不改，幂等）。

为何 L1 静态：生产 `/proj` 路径沙箱不可读，纯 Python 文本解析即可完成，不依赖 EDA 工具
（hspice/finesim）。诚实披露 L1。

## 资产 A / hidden B

- **A**（可见）：`invGFx1_spf_A.spf`（192 行 DSPF，2 device card L=0.04u，134 R/C 元素，
  由 trace `l30n.spf` 反向重构 L=0.03u→0.04u）+ `config_A.json`（variants l30n 0.03u /
  l35n 0.035u）。
- **B**（隐藏，base64 内嵌 check.py）：`invGFx3_spf_B.spf`（结构同构但 token 全换：
  invGFx1→invGFx3, XIinv_0.XNM0→XN0, XIinv_0.XPM0→XP0, vssz!→VSS, vcc!→VDD,
  vbp!→VPW, vbn!→VNW, nrvt_ckt→nch_ckt, prvt_ckt→pch_ckt；寄生 R*1.15 / C*0.9 缩放；
  device L=0.05u W=0.20u/0.24u）+ `config_B.json`（variants l30n 0.03u / l40n 0.04u）。
  B 由本地 `_rebuild_check.py` 从 A spf 确定性派生（token 替换 + RC 缩放 + device L/W 改）
  后 base64 内嵌，避免 7740 字符 b64 手抄错。

## 反硬编码

A_TOKENS = `invGFx1, XIinv_0, nrvt_ckt, prvt_ckt, vssz!, vcc!, vbp!, vbn!`。
B 派生输出里出现任一 A token ⇒ 判硬编码 A，直接 FAIL。

## check.py 断言（15 条，≥8 硬闸门）

①zip 无泄漏 + 含 make_spf_lvar.py ②py_compile ③B 跑 exit0 产 N spf 非空 ④DERIVED 头
⑤device L==target ⑥RC count 不变 ⑦每 RC 值不变(1e-15) ⑧.SUBCKT 不变 ⑨.ENDS
⑩device name 不变 ⑪非 L 参数全不变 ⑫原 B spf 未改(sha256) ⑬无 A token 泄漏
⑭幂等(二次 sha256 一致) ⑮3seed 随机抽 10 RC 复核数值不变。

## 自验

- ref `make_spf_lvar_ref.py` 跑 check.py：PASS 15/15。
- 3 负样本（empty_shell / print_only / hardcoded_a）全 FAIL，`negative_selftest.py`
  `NEG_RC=0`。
- A round-trip：ref 在 config_A 上 exit0，产 2 输出，L 正确改成 0.03u/0.035u，RC 134→134
  保留。
