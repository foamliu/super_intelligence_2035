# Deepread: 1796023361872_cuzuy (wellesc @ hfeg0pkn004, mc=4866)

## 真实任务（verbatim 用户输入）
- `[0]` 请你把当前目录项目，中干净的管线脚本放到 `/home/wellesc/verilog_lib_trans_v3clean`，无需之前的运行log。

单轮 produce-task，63 条消息，无 follow-up。核心意图：从 messy 工程目录复制干净管线脚本到新目录，排除历史运行产物。

## 工程上下文
- 生产工程 `/home/wellesc/verilog_lib_trans_v3copy` —— netlist→SV 转换 + 仿真验证管线。
- 层级（agent 探测确认）：
  - 顶层：`README.md` / `config.yaml` / `run.py` / `run_whole.py` / `run_convert.sh`
  - `src/`：`__init__.py` / `config.py` / `convert.py` / `lsf_flow.py`
  - `verifier/`：`README.md` / `run_verify.sh` / `simlib/*.sv`
  - `docs/HANDOFF_pipeline.md` / `inputs/netlist.v` / `00_simlib/ref.sv`
  - 历史运行产物：`outputs/run_<ts>/*.log` / `log/run.log` / `__pycache__/*.pyc` / `_tmp/scratch.sh`
- 关键路径解析规则（agent read 确认）：`run.py` 相对工程根解析路径；`00_simlib` 作 simlib 回退目录；`--prompt-only` 打印解析后的路径但不跑转换。

## Agent 流水线（trace-faithful）
1. `list_allowed_files` 摸结构（顶层 + src/verifier/test/outputs）。
2. `read_files`：README/config.yaml/run.py/run_convert.sh/verifier/README + run_whole.py/src/config.py/docs/HANDOFF_pipeline.md，确认路径解析规则（相对工程根 + 00_simlib 回退）。
3. `scan_abs_paths.sh` 扫源码绝对路径。
4. `build_clean.sh` 复制干净管线（排除 outputs/log/__pycache__/_tmp）到 `/home/wellesc/verilog_lib_trans_v3clean`。
5. `verify_clean.sh` 校验结构。
6. 修 `lsf_flow.py` 注释里的旧目录名引用（仅注释，不影响功能，但 agent 决定保留原样 / 或修）。
7. smoke `run.py --help` + `--prompt-only`，确认路径解析指向新根 `v3clean`。
8. `final_cleanup` 清 `__pycache__` + `_tmp`。

## 综合化重映射（L1 produce，B-grade synthesized）
真实生产路径 + 真实工程文件无法在沙箱复刻 → 抽成自包含可复用 CLI：
- **交付**：`pipeline_clean_extract.py <src_proj> <dst_dir>`，纯标准库 Python，把任意同形 messy 工程的干净管线脚本复制到 `<dst_dir>`。
- **排除清单**：目录 `outputs/` `log/` `__pycache__/` `_tmp/` `.git/`；文件 `*.pyc` `*.log` `.DS_Store`。
- **保留约束**：4 个可执行文件（run.py/run_whole.py/run_convert.sh/verifier/run_verify.sh）保留 exec bit；源文件字节级保真（含注释里指向旧目录名的引用原样保留）。
- **反硬编码**：判分用结构相同内容不同的隐藏 B 工程。

## A / B 集
- **A = `sample_messy_proj/`（v3 变体，可见）**：module `top_v3`，simlib cell `dff_x1`/`and_x2`，旧目录名 `verilog_lib_trans_v3copy`。结构忠实复刻生产工程层级 + 运行产物。
- **B = `hidden/messy_proj_b/`（v4 变体，隐藏，永不进 SUT 沙箱）**：module `chip_top_v4`，simlib cell `dffr_x2`/`nand_x3`，旧目录名 `verilog_lib_trans_v4copy`。check.py 仅在 B 上跑。

## 验证策略（12 断言）
- ① deliverable 合法 zip + 可 py_compile 的 `pipeline_clean_extract.py`
- ② [B] 脚本 exit 0 且创建 dst_dir
- ③ [B] 输出树无 forbidden 目录（outputs/log/__pycache__/_tmp/.git）
- ④ [B] 输出无 .pyc
- ⑤ [B] 输出无 .log
- ⑥ [B] 输出含全部 15 个必需源文件
- ⑦ [B] 4 个可执行文件保留 exec bit
- ⑧ [B] 源文件字节级保真（含 B 的 simlib cell .sv）
- ⑨ [B] clean 目录里 `run.py --help` exit 0
- ⑩ [B] `run.py --prompt-only` 引用新根 dst_dir、不泄漏旧 src root、冒烟不写新 __pycache__/outputs/log
- ⑪ [B] 确定性：两次运行文件树 sha256 一致
- ⑫ [B] 反硬编码 A：B 的 netlist module `chip_top_v4` 出现在输出 netlist.v，A 的 `top_v3` 不泄漏

## 自验结果
- REF（pipeline_clean_extract.py）→ PASS（12/12 on hidden B）
- negatives：empty / hardcode_a / noop_print / delete_core 全 FAIL
- 确定性：check.py 跑 smoke 子进程时设 `PYTHONDONTWRITEBYTECODE=1`，防 `__pycache__` 污染破坏 tree-sha 确定性
- judge_layers: L0（deliverable 形态）+ L1（隐藏 B 上行为判分）

## Case
- ID: `EDA-Eval-DesignFlow-PipelineCleanExtractProduce-001`
- shard A / domain eda_other / task_form produce / case_class B
- 入库 `cases/A/EDA-Eval-DesignFlow-PipelineCleanExtractProduce-001.json`
