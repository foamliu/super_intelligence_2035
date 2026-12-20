# trace_deepread: 1796092114312_0crjn — Solido MC 随机参数锁定 & 脚本-hspice vs Solido MC 结果对比

- **user/host**: e0030760 @ hfhds201 (used user, 21 B-cases; session 本身 fresh, 不在台账)
- **mc**: 69; keywords: hspice:612;netlist:123;.def:84;schematic:8;aether:5;spectre:39;pdk:...
- **session file**: `/home/e0030760/.cline/data/sessions/1796092114312_0crjn/1796092114312_0crjn.messages.json` (571KB, 63 msgs, .75 本地可达)
- **model**: cline (agent=????)

## 用户意图（5 轮 Q&A，纯分析/诊断型，无脚本交付）

1. **U#0**: Solido MC 仿真时能否固定特定随机数，只看某一个随机数的变化？
2. **U#14**: Solido 2022.1.2 + hspice，路径 `/proj/lacaa/V0/workdir/e0039809/solido/CH252_Single_Bitcell_fix/results/HSV-27`，如何锁定特定随机参数（如只变 mis_mod_4）？
3. **U#34/35**: Variation 面板只能选器件，不能选特定 mis_mode — 确认 UI 限制。
4. **U#40**: 对比两组 100 次 MC 结果（脚本跑 hspice `/proj/lacaa/.../MC_hspice/.../ttg_25C_0.541V_inject_WSNML_inj_run2` vs Solido `.../results/MC-7`），分析 mis 关联为何有差异？取随机数方式是否一致？

## assistant 交付（纯知识/分析，无脚本产出）

- A#13: 解释 Solido MC 锁随机数方法（固定 RNG seed + 只留目标参数随机）
- A#33: 深读 HSV-27 工程配置 `transformed-model-file.svd`，发现 9 个本地失配随机源 `sda_rnd_mis_0..8_local`（标准正态），映射到物理量：mis_0=dxl, mis_1=dxw, mis_2=dtgaa, mis_3=deot, **mis_4=dphig(功函数/Vth失配)**, mis_5=deta0, mis_6=du0, mis_7=dvsat, mis_8=drdsw。模型写法示例：`dphig_hc_pd_mis = '0 + daphig_hc_pd*0.001*geo_fac_1*sda_rnd_mis_4*mismod*localfactor'`
- A#36: 确认 HSV Variation 面板只能选 device 级（如 XWSNML），不能选器件内 mis_mod_0..8 — UI 真实限制
- A#39: 查采样 netlist `corner-specific/00000/HD_..._WSNML.netlist`，随机值以 Python format string 注入：`sda_rnd_mis_4_local='%(XWSNML_XPU2__rnd_mis_4_local)s'` — 锁定方法：在采样脚本里把其余 mis_N 的值固定为 0，只让 mis_4 取随机
- (U#40 的 MC 结果对比分析未在 63 msg 内完成 — trace 可能截断或用户中断)

## 可移植内核评估

- **任务类型**: analysis-Q&A（Solido MC 方法论 + 工程配置诊断）。TASK.md §任务初衷明确 analysis-Q&A 合法。
- **可移植性挑战**: 
  - 核心数据在 `/proj/lacaa/...` 生产路径（.svd 模型文件、MC 结果目录），非可移植
  - 交付是知识/分析，非脚本/数据产物
  - 要造 design_flow case，需合成一个 `.svd`-like 模型文件（含 sda_rnd_mis_0..8 映射）作为附件，让 SUT 写脚本解析映射 + 生成"锁定特定 mis_mod"的采样配置
- **潜在 case 形态**: L1 script_only — 给 synthetic .svd 文件，SUT 写 parser 提取 mis_mod→物理量映射表 + 生成 lock 配置（指定 mis_4 随机、其余=0）。check 验映射正确性 + 配置格式。
- **判定**: 可造但需 20-30 min 合成（synthetic .svd + hidden B + check ≥8 断言 + negatives）。本轮时间不足（pool 扫描+accessibility 调试耗尽预算），留 claim 待下轮合成。

## 本轮选料环境发现（重要）

1. **remote-host trace NFS-purge 问题**: hfeg0pfn003/hfeg0pfn004/hfeg0pkn003/hfeg0pkn004 上 `ls` 能看到 trace 文件（stale NFS cache），但 `cat`/`stat` 失败（file purged）。**.75 (hfhds201) 本地 trace 可靠可达**。
2. **session 是目录不是文件**: 路径 = `/home/<user>/.cline/data/sessions/<slug>/<slug>.messages.json`（目录内同名 .messages.json）。此前 a36vu/sytnk 直 cat 失败部分因此（但 a36vu 确实 file-not-found）。
3. **B-spice fresh 池 on .75**: 316 B-spice-dominant 候选，top-40 (mc≥214) 全 used。fresh 候选多在 remote host（NFS-purged）。.75 本地 fresh 可达的 B-spice 候选: 0crjn(mc69)/zx1or(mc14)/videv(mc11)/wzwop(mc10)。
4. **排除集方法学已修**: 本轮用 4-shard 台账并集(5536 slugs)做排除，修了 r1816 指出的 bug。

## 复用提示
- 0crjn trace 在 .75 本地，下轮直接 `python3 -c "import json; d=json.load(open('/home/e0030760/.cline/data/sessions/1796092114312_0crjn/1796092114312_0crjn.messages.json'))"` 读取
- synthetic .svd 需含 `sda_rnd_mis_0..8_local` 参数 + `dphig_*_mis = '...*sda_rnd_mis_4*mismod*localfactor'` 形式
