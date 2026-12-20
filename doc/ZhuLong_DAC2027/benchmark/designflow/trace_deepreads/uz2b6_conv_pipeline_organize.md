# Deepread: 1795508433333_uz2b6 — wellesc Verilog netlist conversion pipeline output organization

- **session**: 1795508433333_uz2b6 (wellesc, hfeg0pkn004/10.129.2.13, mc7958 netlist主导, D-pure)
- **ledger**: fresh (not in any shard ledger)
- **user intent**: 用户对 `run_whole.py`（LLM 驱动 Verilog 网表转换 + xrun 仿真验证 + AI 修复的端到端流水线）的输出目录做结构化整理
  - 请求1 (090303 目录): 新建 convert_result/（PASS 合并文件 <name>_PASS + NeedReview 合并文件 <name>_NeedReview + onecell_result/ 存每 cell 转换后网表）+ sim_logs/（每 cell 仿真目录，Fail/XRUN_ERROR 修复 rerun 的建 <cell>_Rerun1/_Rerun2）
  - 请求2 (100221 目录，本会话核心): (1) sim_logs 下不能有额外 <netlist>/ 一级目录（扁平化）；(2) 判定 work/ conv/ *_gld.v block_*.txt 用途与去留；(3) 临时中间文件/文件夹改用隐藏（点开头）命名，_staging__ 不以 __ 结尾避免 shell 通配误匹配
- **关键产物**: run_whole.py 改造 + 100221 目录实际迁移
- **reframe**: `conv_pipeline_audit.py` — stdlib 审计器：扫描转换流水线输出目录，逐 cell 解析 status.json + 校验 converted.v 的 module/endmodule 语法 + 检测 sim_logs 嵌套层 + 解析 rerun (_RerunN) + grep xrun.log 的 XRUN_ERROR/Test PASSED + 识别可删 temp (work/conv/*_gld.v/block_*.txt) + 识别 _staging__* 保留 → 结构化 JSON 报告
- **判分牙齿**: 14 断言（status/module_valid/rerun/flatten_needed/sim_status/removable_temps/staging_files 随机抽样重算 + 三假 FAIL）
- **portable**: 是（纯 stdlib 目录扫描 + JSON，不依赖真实 LSF/xrun）
