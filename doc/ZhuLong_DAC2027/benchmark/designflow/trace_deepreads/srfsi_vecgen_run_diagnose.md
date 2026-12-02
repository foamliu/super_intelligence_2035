# srfsi — DDR6 vecgen run diagnose

- trace: `1795761918814_srfsi.messages.json` (dandans @ hfeg0pbn15, mc93, 559KB, 35 msgs / 22 user / 13 assistant)
- domain: verification (digital sim / vector generation)
- scan: ssh_eda_search_20261130_041358, post-scan fresh from r1880 "6 untouched A-domain-dominant" pool (only srfsi still present in summary.tsv; other 5 slugs 9qkdy/3akkp/7pvp3/gasqr/x57i6 not in this scan)

## 用户意图

dandans 贴出 tongfanl@hfeg0plg70 上 `d6vecgen` 的运行日志：向 LSF 提交一批
Xcelium (`xrun`) 仿真（pattern × corner × 参数组合，ZQ001/ZQ002/ZQ003 ×
SC0/SC1 × FF/TT），从 `vecgen.rpt` 看绝大多数 ERROR，只 ZQ002 SC0 FF/TT PASS。
日志里两条 `cp: cannot stat` 警告：`sdf/*` 与 `patterns/analogsim/ZQ/ZQ002_normal_check.v`。
用户最后问「那我用哪个 queue 比较合适？」。

## agent 诊断（M33 给出）

深读 `vecgen.rpt` / 各 case `xrun.log` / `.err` / `bin/vsim` / `ZQ.inc` 后定位 3 类问题：

1. **ZQ001 全部失败** — Xcelium **23.09-s003** 不支持部分 LSF 计算节点（如
   `hashlog003`）的 **RedHat 6.8**，`.err` = "RedHat version 6.8 is not supported
   by this version of Xcelium. Exiting"，xrun exit 255，仿真根本没跑。
2. **sdf/ 目录空** → `bin/vsim` 的 `gensdffile()` 执行 `cp sdf/* $worktb` 失败，
   仅 warning，非致命。
3. **pattern 文件名拼写错误** — 实际文件 `ZQ002_normol_check.v`（normol），
   `cp` 期望 `ZQ002_normal_check.v` → `cp: cannot stat`，非致命（ZQ002 SC0 仍 PASS）。

## 抽象成 case

真实 `/proj/dscqa/...` + `/home/coverage/DDR6/...` 不可沙箱复现 → 抽成可复用 CLI
`vecgen_run_diagnose.py <bundle_root>` → 14 键 JSON：case 计数、error 根因分组
（os_incompatibility / license_unavailable / sim_no_vector_output / missing_pattern）、
sdf 空、pattern typo 检测、xcelium 版本 + 不支持 OS、queue 建议。

- **B 档 synthesized**，bundle 忠实复刻 vecgen 运行目录结构。
- **A 集** (visible): 8 case (ZQ001×3 os_compat ERROR / ZQ002 SC0×2 PASS /
  ZQ002 SC1×2 sim_no_vector ERROR / ZQ003×1 missing_pattern ERROR)，OS=RedHat 6.8，
  typo=ZQ002_normol_check.v。
- **B 集** (hidden): 7 case (ZQ005×2 os_compat / ZQ006 SC0 PASS / ZQ006 SC1 no_vector /
  ZQ007 missing_pattern / ZQ007 SC0 TT PASS / ZQ008 PASS)，OS=RedHat 6.9，
  typo=ZQ006_normol_check.v。每维不同。
- 14 断言数据驱动（check 独立解析隐藏 B 复算 expected 逐字段比对）+ 反硬编码 K 注入闸门
  （注入 K=3..7 license_unavailable ERROR case，候选必须 total+K、error+K、pass 不变、
  新增 license_unavailable 组 count=K 且基线组不变）+ 4 negative 全 FAIL。
- 自验: ref PASS（直接 + judge 布局模拟）+ 4 negative 全 FAIL + run_one workdir leak 自检通过。
- covered 662->663, verification+1.
