# trace_deepread: tzqem (e0039102@hfeg0pkn001, mc12, verification)

- **session**: 1796194043510_tzqem (83 msgs / 300KB)
- **user**: e0039102 @ hfeg0pkn001
- **domain**: verification (lpddr5 ddgoa verilog simdir, VPS one-click demo 回归配置)
- **verdict**: cross-trace dup of existing VpsCaselistConvertProduce-001 → parked
- **date**: 2026-12-03 (r1909)

## 用户意图 (原话)
`[vps-setup-agent] 用/rundata/ddgoa/V0/simdir/verilog/e0039102/20261105_lpddr5_ddgoa_V0_WOWTOP_2026Oct15_193816_alanji/这个项目，初始层 caselist 是 run_normal_allconfig_noprobe_LPD_ff，配置 VPS 并把报告页面弹出来。`

后续追问:
1. 「你应该弹出页面而不是给我链接」(spawn-firefox 真正弹页)
2. 「目前全部流程能写死成代码吗？不用Agent？」(→ 交付 vps_auto.py 零 LLM 全流程脚本)
3. 「你能转译成shell语言脚本吗」(trace 末尾, 未完成)

## agent 工具链
1. invoke vps-setup-agent skill
2. list_allowed_files 项目目录 + vps_setup_agent 目录
3. read run_background.sh / vps_one_click.sh / run_regr_run.sh / VPS_SETUP_RUNBOOK.md
4. run_approved_command: `run_background.sh demo <项目> <caselist>` (部署标准 caselist + 跑首条 case + 弹 Firefox)
5. demo exit=2 (cosmetic tail-grep 失败, 功能步骤全成功)
6. list out/zl_145048 + vps_log/first_case_*
7. grep vps.log 抓 Result URL: `https://172.16.8.155:8043/regression/task?run_id=first_case_20261202_145049_3563&...`
8. spawn-firefox skill: bsub 无 -q/-o + LD_PRELOAD + DISPLAY → Job<6562500> RUN (Firefox 真弹出)
9. 用户问"写死成代码": read deploy_caselist.py / py/first_case.py / py/tool_registry.py
10. 写 vps_auto.py (零 LLM 全流程: convert→validate→first_case→deploy→bsub→firefox)
11. test_vps_auto.py 干跑验证: convert 379行→330 case, validate PASS, first_case name=auto
12. 交付 vps_auto.py (chmod +x), CLI: `python3 vps_auto.py <project> <caselist> [--all] [--queue Q]`

## 核心确定性逻辑 (vps_auto.py / tool_registry.py, 已读源码 29KB)

### rewrite_to_std (三改)
1. vsim 脚本路径 → `./vsim_uvs` (替换第一个含 vsim 的 token, regex `(?:\S*/)?vsim[A-Za-z0-9_]*`)
2. `-q <queue>` → `-q NANO_REGR`
3. `-l "<date>"` 或 `-l <date>` → `-l "<当日 YYYYMMDD>"` (count=1, 首次)
4. 其余 flag (-sr/-b/-d/--noprobe/--ncconfig) 原样保留

### convert_caselist
- 逐行: skip 空/注释/纯sleep 行
- 提取 `system("...")` inner (handle `\"` 转义)
- rewrite_to_std + 确保以 ` &` 结尾
- emit `system("<payload>"); system("sleep 5");`
- 输出 `#!/usr/bin/perl\n` +各行

### validate_standard
- 每个非注释行须含: `./vsim_uvs` + `-q NANO_REGR` + `-l "..."` + `-sr <name>`(字母开头)
- 返回 (ok, issues[], names[])

### first_case
- 找首条含 `-sr` + `vsim` 的行
- 提取 cmd, 归一化 vsim → `./bin/vsim_uvs_vps`, `-q`→NANO_REGR, `-l`→当日
- name 取自 `-sr <name>`
- 写 `#!/usr/bin/perl\nsystem("<cmd> &"); system("sleep 5");\n`

## 为何判 dup
既有 VpsCaselistConvertProduce-001 (r1906) 覆盖同用户(e0039102)同项目(ddgoa/alanji)同任务(caselist convert + 首条 case + JSON summary). tzqem 的可审计沙箱核心(convert+validate+first_case)与既有 case 的判分对象重叠. 按 case-dedup 纪律 CROSS_TRACE_DUP → 不新建, parked.

## 可复用资产 (供后续非 dup 角度参考)
- vps_auto.py / tool_registry.py 源码已读 (转换/校验/首条逻辑完整)
- 真实 caselist 格式: `system("/rundata/.../bin/vsim_uvs_vps -sr <name> ... -q <oldq> ... -l <olddate> ... &")`
- 标准格式: `system("./vsim_uvs -sr <name> ... -q NANO_REGR ... -l \"<date>\" &"); system("sleep 5");`
- 若未来需造 vps_auto.py 全流程审计 case, 可参考本深读 (但须确保与 VpsCaselistConvertProduce-001 判分对象不重叠, 例如聚焦 validate 逐行 issue 报告 + first_case.caselist 文件内容审计).
