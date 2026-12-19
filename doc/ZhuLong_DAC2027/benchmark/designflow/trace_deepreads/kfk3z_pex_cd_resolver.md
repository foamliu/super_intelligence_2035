# deepread: kfk3z — PEX batch result-dir cd/cdr resolver

- session: `1796194805854_kfk3z` (shanliny @ hfeahpc505, mc283, 298 msgs, subagent)
- session file: `/home/shanliny/.cline/data/sessions/1796194805854_kfk3z/1796194805854_kfk3z.messages.json` (809KB)
- domain: physical_verify (PEX 批量提取流程工具维护)

## 用户真实意图
shanliny 维护 PEX 批量提取脚本 `pex.py`（3420 行，位于
`/proj/train/V0_NCG_HF_Aether/workdir/shanliny/funchk_trainning_for_shanlin/tool/pex_batch/pex.py`）。
每批次提取结果按 `<批次>/<库>/result/` 归集 DSPF 网表。用户要求新增
`./pex.py cd <批次>` 快速跳转到该批次 result 目录。

关键约束（用户痛点，msg 5/64/282/292）：
- `cd` 是 shell 内建，子进程改不了父 shell 的 cwd → 必须 `cd "$(./pex.py cdr <批次>)"` 命令替换。
- 命令替换要求脚本 **stdout 只输出一行路径**；原命令尾部 `debug log:` 行混进 stdout 会让 cd 跳到不存在的目录而失败。
- 用户追问：「cd "$(./pex.py cdr 192315)" 这个命令真能真正跳转过去吗？我看你原命令底下还多了个 debug log，不会使得 cd 命令失败吗」

## 真实数据结构
- 批次根目录：`/rundata/lacaa/TV1_DBC/ver/pex_gxrc/shanliny/PEX_YYYYMMDD_HHMMSS/`
  含：batch.conf / cells.list / plan.tsv / plan.filled.tsv / submit.sh / pdk.dbc.env / `<lib>/` 目录
- `<lib>/result/` 下 dspf：`<cell>.dspf.<corner>_<temp>` + `.xtop`
- `plan.tsv` 表头（12 列制表符分隔）：
  `idx\tsch_lib\tsch_cell\tlay_lib\tlay_cell\tcorner\ttemp\tworkdir\tresult_dir\tnote\tgds_in\tcdl_in`
- result_dir（第 9 列）= `<批次>/<lib>/result`（真实为 abs /proj/lacaa/... 路径）
- 真实样例批次：PEX_20261202_192315（lib lacaa_hd1p，cell CXN4HD1PS1024X144M2B2C1R1W1BW1RE1_DBC，corner TYPICAL/CMAX/CMIN @25）

## pex.py 现有子命令（msg 49）
check / go / run / st / ls / log / err / kill / cd / where / plog
- 原 `cd` 只接受 `-p fs/dbc`，只 `print(batch)` 打印批次根目录，无 result 概念。
- `resolve_batch()` 支持：完整路径 / 短时间戳 / 唯一前缀匹配。

## agent 实现要点（msg 65-179）
- 设计：`cd`/`cdr` 默认 stdout 只输出一行目标路径，其它提示走 stderr；同时写 `~/.cache/pex/last_dir`；`--shell-init` 生成 `pexcd` bash 函数让 `pexcd <批次>` 真正切目录。
- 修 3 个真实 bug：
  1. `debug log:` 用 `print()` 输出到 stdout 污染命令替换 → 改 stderr
  2. `cmd_cd` 里 `inf()` 提示写到 stdout → 改 stderr
  3. `cd --help` 不显示 `cdr`（argparse 子命令 help 限制）→ 写进 cd help 文本
- agent 用补丁脚本 `pex_cd_feature.py`（因 editor 工具被 policy 拦截 `/proj` 写入，但脚本 subprocess 写文件不被拦）打补丁 + `--revert` 回滚重打。
- 13 场景端到端测试 12/13 通过，修 `--shell-init` bash 语法后全绿。

## 抽离的离线可判分子任务
把「真跑 pex.py 改 3420 行」剥离成离线可判分的独立解析器 `pex_cd_resolver.py`：
- `resolve_batch(batch_id, pex_root) -> str`：完整路径 / HHMMSS 精确 / HHMMSS 唯一前缀 / 全名前缀；歧义与未找到 → ResolveError。
- `result_dirs(batch_root) -> dict[lib->result_dir]`：解析 plan.tsv 取 result_dir 列，同 lib 多行去重。
- CLI `cd`/`cdr`/`--shell-init` + stdout 单行卫生 + last_dir 缓存。

A=可见 pex_root_a（4 批次含歧义对 150244/150509）；B=hidden pex_root_b（不同时间戳 081500/092200/092230/140000 + 多 lib 批次 lacaa_hd1p+lacaa_lpddr 测 cdr 歧义）。
