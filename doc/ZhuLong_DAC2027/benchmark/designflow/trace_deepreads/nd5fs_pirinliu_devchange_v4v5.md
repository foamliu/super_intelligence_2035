# deepread nd5fs — pirinliu@hfeg0pkn001 (mc57, characterization MOS-DC-GUI v4 evolution)

- **session**: `1796102791249_nd5fs.messages.json` (1.01 MB / 203 msgs / 4 distinct human inputs + 3 repeats)
- **user/host**: pirinliu @ hfeg0pkn001 (10.129.2.x)
- **domain**: characterization (MOS 单管 DC 表征 GUI 工具 device_change)
- **siblings** (同 user/project 不同 session, 不同子任务): `1ta5j` (LSF 等待循环硬化, r1735 GOLD LsfWaitLoopHardenProduce-001) · `r6wjn` (MOS char deck 生成, r1733 GOLD MosCharDeckGenProduce-001) · `xieo6` (未造, mc57 hspice:23/netlist:23, 待评估)
- **trace_source**: real, mc57 hspice:23/netlist:23/schematic:8 (hspice-dominant, eda_trace_20261203.log fresh — 不在任何 4-shard ledger)

## 真实任务流（human inputs）

- **H0 (msg0)**: context summary — V3.0 已完成编译通过 (`/home/pirinliu/Desktop/device_change_v3/` 含 `mos_dc_gui_v3.0.py` + `run_mos_gui_v3.0.sh`)；VTSAT drawing/real UI、统一温度、overall 全量零删改已落地；待部署 /proj + 实跑验证。
- **H1 (msg1)**: 「现在记录v4版本更新，首先模型库里默认的w和l还没改，默认应该是100n和30n，现在直接把模型库里的temp取消掉吧」→ v4 改动批次 1: 默认 w/l→100n/30n + 去掉 temp 输入框
- **H2 (msg92)**: 「我现在提的你只需要记住就行了，直到最后我让你改你再改。VTSAT里有灰色的real-size了，但是我希望里面有数值，跟着drawing size走，以及公式也不对，应该是 drawing size 乘以 shrink 等于 real size」→ 记录待改 (公式 drawing×shrink=real, 非 /shrink)
- **H3 (msg94)**: 「VTSAT里现在可以一次跑四种器件，请帮我把DC和gm列也改为一次可以跑四种，然后电压也改成三个可选项，和温度一样（dc是vcc可选）然后无需确认更新v4」→ v4 改动批次 2: DC/gm-Id 4-flavor + multi-VCC
- **H4 (msg200-202, 3x repeat)**: 「为什么vtsat的vcc可变是不可选的，请改过来。其次temp3的默认值改为130，temp1的默认值为45。以及drawing=real/shrink这个没有改，请改过来。最后大标题上改成v5，直接修改运行。」→ v5 请求 (本 session 未完成 — 最后 assistant msg=199 是 v4 完成报告)

## agent V4 交付（msg 199, 5 项改动全部落地+验证）

**交付物**: `/home/pirinliu/Desktop/device_change_v4/mos_dc_gui_v4.0.py` + `run_mos_gui_v4.0.sh` + `device_change_改动记录.md` + `check_v4.py`

1. **默认 w/l 统一 100n/30n**: PARAM_DEFS(DC) `1.6e-6/0.24e-6`→`100n/30n`; GMID_PARAM_DEFS `1u/36n`→`100n/30n`; VCC_PARAM_DEFS `3u/35n`→`100n/30n`; TEMP_PARAM_DEFS `3u/35n`→`100n/30n`; VTSAT 已有 `100n/30n` 不变
2. **DC/gm-Id 4-flavor**: 新增 `_build_mode_flavors()` 方法; NMOS/PMOS 各 4 勾选框+名称输入(默认前3勾选 `nulvt_ckt/nuhvt_ckt/nrvt_ckt/nlvt_ckt`); 新 frame `pf_dc_flavors`/`pf_gmid_flavors` 跟随模式切换显隐; `RunConfig` 新增 `dc_nflavors/dc_pflavors/gmid_nflavors/gmid_pflavors`; worker 循环遍历 flavor; overall CSV 加 `dev` 列(如 `nmos_nulvt_ckt`)
3. **VCC multi-select**: Vcc1(必填,默认0.875)+Vcc2(勾选,默认0.765)+Vcc3(勾选,默认0.985); 新增 `_read_vccs()`/`effective_vccs()`/`_vcc_label()`; multi-VCC 文件前缀 `v<V>V_`; overall CSV 加 `vcc` 列; VCC/TEMP 扫描模式下 VCC 行隐藏
4. **VTSAT real-size 公式修正**: `_compute_real`: `drawing×shrink=real`(原 `/shrink`); `_refresh_vtsat_real` 反向联动: `drawing=real/shrink`
5. **各参数区 temp 输入框去掉**(保留内部 temp key 供 bench gen/on_reset/_collect_cfg)

**agent 关键工具链**: read_files (读 V3 源) → editor (copy_v4.py 复制 V3→V4) → run_approved_command (跑 copy) → editor (逐处改 w/l/去 temp/加 flavor/加 multi-VCC/修公式) → editor (check_v4.py 验证脚本) → run_approved_command (py_compile + 逻辑检查)

**踩坑** (agent 自述): copy_v4.py 被意外重跑(grep 调用副作用)→ V4 被 V3 覆盖回退 → 只 header edit 存活 → 全部重做。教训: copy 脚本只跑一次, 编辑后不再调含 copy 副作用的命令。

## reframe 选型（合成预案 · 待 r1739 兑现）

**选 H1+H2+H3 的 V4 代码变换子任务** (最确定性、可离线 [L0,L1] 便携):

- **场景**: 用户有 MOS DC 表征 GUI 工具 V3 源码 (`mos_dc_gui_v3.0.py`, tkinter), 要求升级到 V4: ① 默认 w/l 统一 100n/30n ② 去掉各参数区 temp 输入框(保留内部 key) ③ DC/gm-Id 增加 4-flavor 多器件 ④ VCC multi-select(3 档) ⑤ VTSAT real-size 公式 `drawing×shrink=real`
- **交付**: 修改后的 `mos_dc_gui_v4.0.py` (Python 源码)
- **判分 [L0,L1] ≥10 断言** (静态 AST/regex + 行为):
  - a. `py_compile` 通过
  - b. PARAM_DEFS w 默认 = 100n (1e-7 或 '100n')
  - c. PARAM_DEFS l 默认 = 30n
  - d. GMID/VCC/TEMP_PARAM_DEFS w/l = 100n/30n
  - e. `_compute_real` 含乘法 `*shrink` 非 `/shrink`
  - f. `_build_mode_flavors` 方法定义存在
  - g. `_read_vccs` 或 `effective_vccs` multi-VCC helper 存在
  - h. temp Entry 输入框从参数区移除 (无 `temp` label 的 Entry widget)
  - i. 版本 header/title 含 v4 (非 v3)
  - j. **hidden B 行为守卫**: 给定 hidden V3-B 源 (不同起始 w/l 如 `2u/40n` + 不同 shrink=0.85), 候选需产出正确变换 — `_compute_real(drawing, shrink)` 返回 `drawing*shrink` (行为测试, 非字面匹配)
- **hidden B**: V3-B 变体 (w/l=`2u/40n`≠`1.6e-6/0.24e-6`, shrink=0.85≠原值, flavor 默认名不同) → 守卫硬编码 A 值的解析器
- **negatives** (≥3): neg_empty_shell / neg_print_only / neg_v3_unchanged (V3 原样提交不改) / neg_hardcode_shrink (公式写死 0.9 不读参数)
- **3-fake**: 空壳 / 只 print / 删核心(`_compute_real` 仍 `/shrink`) 全 FAIL
- **资产需求**: 需从 hfeg0pkn001 经 .75 fetch `mos_dc_gui_v3.0.py` (V3 源, 预计 ~30-60KB tkinter 脚本) 作 A; 合成 V3-B 变体作 hidden B
- **sibling 声明**: case JSON metadata 需加 `subtask_id: nd5fs-devchange-v4-upgrade` + `sibling_cases: [LsfWaitLoopHardenProduce-001, MosCharDeckGenProduce-001]` + `subtask_note: 同 user/project 不同 session 不同子任务(GUI v4 升级 vs LSF 硬化 vs deck 生成)`
- **Q2 桩体检**: 判分含 hidden B 行为守卫 (cond j: `_compute_real` 行为测试) → "形状对但公式错"的提交 FAIL → 非纯结构匹配, 有牙

## 备注

- V5 请求 (msg200-202) 本 session 未完成 (最后 assistant=199 是 V4 报告) — 不造 V5 case (无交付)
- eda_trace_20261203.log 是比 summary.tsv 更新的数据源 (5507 qualifying sessions vs summary 57688 行); 本 trace 从该日志 spice-dominant fresh 池选出
- .75 可达: open_session/run_commands/close 全 OK (B-r1738 session)
- **DEBT=0 (r1739 已兑现)**: 合成 EDA-Eval-DesignFlow-DevChangeV4UpgradeProduce-001 (characterization [L0,L1] 13cond, GOLD). 资产经 .75 scp hfeg0pkn001 取回 V3 源(155KB)做精简版(405行保留全部5项改动结构), V4 参考解对应 msg199. 自验 ALL GREEN (ref PASS + 3 neg FAIL incl. div_shrink Q2守卫).
