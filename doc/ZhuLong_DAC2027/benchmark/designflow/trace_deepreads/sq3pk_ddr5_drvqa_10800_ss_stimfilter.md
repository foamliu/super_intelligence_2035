# Deepread — sq3pk (ethanw@hfeg0plg103, mc296, verification/digital)

- **session**: `1796620530032_sq3pk.messages.json` (260 msgs / 1.5MB)
- **path on host**: `/home/ethanw/.cline/data/sessions/1796620530032_sq3pk/1796620530032_sq3pk.messages.json` (注意：cline 新版存为目录，session_file 列记录的是 basename，实际在 `<sid>/` 子目录下)
- **host**: hfhds206 (10.129.32.80) / hfeg0plg103 (10.129.8.235) 均可免密 ssh
- **keywords**: verilog:1997;analog:259;netlist:9;rtl:2;aether:2
- **agent**: lead / Act mode
- **updated_at**: 2026-12-07T12:29:43Z
- **user real task (原话)**:
  > `/proj/drvqa/V0/setup/sim/sim_vector/verilog.ddr5.drvqa.1121_spf/log_20261121/vec_*/sim.saved`
  > 10800 SS的环境有变化，需要重新抽激励，请帮我配置好（参考runstimulus_all）
- **second ask (验证)**:
  > 我在 /proj/.../log_20261121_1207/vec_*/sim.saved 里生成实验的，请和 /proj/.../log_20261121/vec_*/sim.saved 里 10800 SS 比较，确保配置正确（比较行内容是否完全一致，除了开头的 # 符号，数量要完全相同）

## 用户真实意图
DDR5 DRVQA (Drive/Receive QA) 仿真激励抽取流程。生产环境 `/proj/drvqa/V0/setup/sim/sim_vector/verilog.ddr5.drvqa.1121_spf/` 下有大量 `vec_<category>_ss.cfg` 配置文件（每行一个 pattern 名，全 SS corner，混合多速率 10000/10400/10800）。用户要：**只抽 10800 速率的 SS 条目**，生成筛选后的 cfg + 一个 `runstimulus_10800_ss` 跑批脚本（仿 `runstimulus_all`）。

## 数据模型（关键，造题依据）
1. **pattern 名格式**: `<TestName>_<params>_<speed>_<corner>.X8`
   - speed ∈ {10000, 10400, 10800, …}
   - corner ∈ {FF, SS, TT}
   - 例: `Golden002_Multi4bank_1GAP_4a4w4rPre_wrarda_WPre_2_tCH_50_BC8_OTF_4b8g_B048c_10800_SS.X8`
2. **`vec_<category>_ss.cfg`**: 每行一个 pattern 名（同 category 多速率 SS 混合）；可能含 header/空行
3. **filter 逻辑**: 保留含 `10800` 的行 → 输出 `vec_<category>_10800_ss.cfg`；无 10800 条目的 category 跳过（如 dfe）
4. **`runstimulus_all` 格式** (vecgen 命令，每 category 一条):
   ```
   #/apps/cad/bin/vecgen -p drvqa -v V0 -f config_Vec/vec_<cat>_ss.cfg -l log_20261121/vec_<cat> [-csgd] [-d "..."]
   ```
   - 一般 category: `-l log_20261121/vec_<cat>`，无 -csgd
   - **csgd**: 加 `-csgd` flag
   - **csgd_p**: **不加** -csgd，且 log dir = `vec_csgd`（与 csgd 共享，非 vec_csgd_p）
5. **category 清单** (10800 SS 条目数): Designer:1, LVHV:50, Loopback:5, Random:36, Refresh:4, Sigma:50, Writeleveling:7, allbank:12, crc:7, csgd_p:2, csgd:100, dualbank:18, ecc:1, golden:29, mpsm:?, multi8bank:?; **dfe: 0 (skip)**
6. **sim.saved**: 仿真输出文件，比较时忽略行首 `#`，行内容+数量须完全一致

## trace 中 assistant 的真实 bug 修复链（牙齿来源）
- bug1: 输出文件名 `vec_vec_<cat>_10800_ss.cfg` 双前缀（gen 脚本 name 推导没去重 `vec_`）→ 修：strip `vec_` 前缀
- bug2: `csgd_p` 误加 `-csgd` flag（应不加）→ 修
- bug3: `csgd_p` log dir 误用 `vec_csgd_p`（应用 `vec_csgd`）→ 修
- bug4: 脚本文件被重复 insert 覆盖（editor 工具事故）→ 重写

## 合成计划（下轮交付，ETA ≤15min）
**case id**: `EDA-Eval-DesignFlow-DdrvqaStimFilterProduce-001` (verification, A档 deliver-script reframe, judge_layers=[L0,L1])

**交付契约**: `submit.zip` 含 `gen_10800_ss.py`
- CLI: `python3 gen_10800_ss.py <config_vec_dir> <out_dir>`
- 读 `<config_vec_dir>/vec_*_ss.cfg`，filter 10800 行 → 写 `out_dir/vec_<cat>_10800_ss.cfg`（无 10800 的 skip）
- 写 `out_dir/runstimulus_10800_ss`（vecgen 命令，csgd 加 -csgd，csgd_p 不加且 log dir=vec_csgd）

**A (可见)**: 3 个 cfg — golden(含 10000/10400/10800 SS 混合, 10800 计 3 条) / crc(10800 计 2 条) / csgd(10800 计 4 条)；+ runstimulus_all 参考 + task.md
**hidden B**: 3 个 cfg — B_random(10800 计 5 条, 异名/异参数) / B_loopback(10800 计 2 条) / B_dfe(**无 10800 → skip**)；+ B_csgd_p(10800 计 1 条, 验 csgd_p 特例: 不加 -csgd, log dir=vec_csgd)；模块名/参数/结构全异 A，反硬编码

**check.py k=12**:
① zip 含 gen.py 非空可 py_compile
② gen 在 B 上 rc=0
③ out_dir 含 runstimulus_10800_ss 脚本
④ out_dir cfg 文件集 = {有 10800 的 category}（B_dfe 不应出现）
⑤ 每个 cfg 仅含 10800 行（无 10000/10400 混入）
⑥ 每个 cfg 行数 == 源 cfg 中 10800 行数（B_random=5, B_loopback=2, B_csgd_p=1）
⑦ runstimulus 含每个非空 category 一条 vecgen 命令（3 条）
⑧ vecgen 路径 `/apps/cad/bin/vecgen -p drvqa -v V0 -f ... -l ...`
⑨ **csgd_p 特例**: csgd_p 命令无 `-csgd`，且 -l 指向 `vec_csgd`（非 vec_csgd_p）— 核心牙齿
⑩ 输出文件名无 `vec_vec_` 双前缀
⑪ log dir = `log_20261121/vec_<cat>`（csgd_p→vec_csgd）
⑫ 反硬编码: B cfg 的 category 名/pattern 名与 A 全不同（grep A 模块名 in 输出 → 无命中）

**negatives (5)**:
- empty_shell: 空脚本 → ①
- no_filter_全量: 不过滤 10800，全行输出 → ⑤
- csgd_p_wrong_flag: csgd_p 误加 -csgd → ⑨
- double_prefix: 输出 vec_vec_ 双前缀 → ⑩
- hardcode_A: 硬编 A 的 category 名/pattern → ⑫

**自验**: REF 12/12 PASS + 5neg distinct FAIL + SKIP_RUN=1 框架部署 OK

## 注意
- /proj/drvqa 生产路径不可达（沙箱），用附件包作业（符合 §1 红线7 软约束：prompt 保留原话路径作场景叙述 + 补附件指引）
- 真实 trace 工具是 lead agent 的 list_allowed_files/read_files/run_approved_command/editor，reframe 成 deliver-script
