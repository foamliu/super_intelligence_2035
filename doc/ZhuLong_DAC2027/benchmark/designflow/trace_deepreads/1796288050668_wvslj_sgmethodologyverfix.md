# trace_deepread · 1796288050668_wvslj · SpyGlass DFT methodology 版本错配 debug

- **session**: 1796288050668_wvslj（agent=lead，28 msgs，mc326）
- **user/host**: carterr @ hfeg0pkn002
- **domain**: verification（CDC/DFT SpyGlass flow）
- **path**: /proj/lacaa/TV1_digital/simdir/carterr/cdc/CXDP/v1.0/demo/cla_top/sg_dft/run/sg.tcl

## 用户意图（逐字）
`帮我debug /proj/lacaa/TV1_digital/simdir/carterr/cdc/CXDP/v1.0/demo/cla_top/sg_dft/run/sg.tcl`

## agent 工具链 / 关键产物
1. `list_allowed_files` + `read_files` 读 sg.tcl / Makefile / sg_constraint.tcl / rtl_list.f
2. 读上一次运行日志 `run/new/dft/dft_scan_ready/spyglass.log`
3. 定位 FATAL：
   ```
   ERROR [4]  Shared C Library 'libtxv-Linux4.spyso' cannot be opened: ...: undefined symbol: _ZN4RTXS5Scope13ForEachSignalE...
   FATAL : Rule-checking aborted - usage or run error
   SpyGlass Exit Code 7
   ```
4. 根因：**methodology 版本错配**。
   - `sg.tcl` 的 `current_methodology` 指向旧 `spyglass/P-2019.06-SP1-1/.../GuideWare/latest/block/rtl_handoff`
   - `make sg` 实际跑 TestMAX `V-2023.12-SP1-1` 二进制（日志 SPYGLASS_HOME=`.../testmax/.../V-2023.12-SP1-1/SPYGLASS_HOME`）
   - 2019 GuideWare + 2023 二进制 → `libtxv-Linux4.spyso` 引用的 `RTXS::Scope::ForEachSignal` 符号在 2023 核心库解析失败 → dlopen 失败 → FATAL Exit 7，三个 goal 全中止
5. 修法：sg.tcl 第 18 行 + Makefile 第 256 行（生成器 `@echo "current_methodology ..."`）同步改 `current_methodology` 路径到 `V-2023.12-SP1-1/.../GuideWare/2023.12/block/rtl_handoff`
6. agent 被策略引擎拦截写项目目录（writableRoot 只 /home/carterr），改为输出「两处精确修改 + sed 一条命令」给用户手改

## 合成决策（B档 reframe，诚实披露）
- trace 原为诊断+手改两处；reframe 为**产出通用修复脚本 `fix_methodology.sh`**
- EDA 核心（methodology/二进制版本匹配机制 + GuideWare 版本目录推导 + sg.tcl+Makefile 生成器同步修复）未预喂，SUT 须从附件证据自行推导
- 诚实披露：生产路径 /proj/lacaa/... 不在沙箱，运行目录还原到附件（assets/run/）
- 判分：3 个隐藏变体（b1/b2/b3，不同 old/new 版本对）真跑脚本 + 14 条独立断言 + 跨变体反硬编

## case
- **task_id**: EDA-Eval-DesignFlow-SgMethodologyVerFix-001
- **domain**: verification
- **judge_layers**: [L0, L1]
- **deliverable**: outputs/submit.zip 含 fix_methodology.sh
- **check**: 14 条断言（12 逐变体 + 2 跨变体），ref PASS + 4 negatives（empty/print_only/delete_line/hardcode_a）全 FAIL
