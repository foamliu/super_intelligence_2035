# trace_deepread — i3f3w SPF 优先信号 RC 提取 + Bank 匹配

**session**: 1796094588412_i3f3w.messages.json
**user/host**: e0045142 @ hfeg0pkn005
**ts**: 2026-11-30 18:43 (post-scan fresh, post 041358 scan)
**size**: 113851B / 70 msgs
**agent**: lead Act mode (agent-policy-engine enforcing, profiles python-runner/shell-runner)
**A-domain keyword density**: 1662 (head 200KB)

## 用户原话（U#1，单意图）

> 我有一份SPF文件，路径是：/proj/decqa/V0/ver/pex/zqwu/20261117/SpineTop_20261117SPF/SpineTop_20261117SPF.spf.TYP_98_RCC，里面记录一些net的RC值，文件中包含类似于"*|NET SapEn2_A2 0.100115PF"这样的行语句，表示SapEn2_A2这根net的电容值是0.100115PF。我现在需要从这个SPF文件提取优先信号的电容、电阻，以及两两Bank的匹配。以B1举例列举优先check的信号list包括：EqMsaN_B1,EqN_B1,GrEn_B1, IsoN_B1, NcEnN_B1, OcNcs_B1, OcPcs_B1,SanEn2_B1, SapEn2_B1,PhEnA_B1,PhEnB_B1,SecG_B1,其中 OcNcs_B1,OcPcs_B1相互之间的匹配也需要检查,SanEn2_B1,SapEn2_B1相互之间的匹配也需要检查.

## 意图解析

1. 从 reduced SPF 文件提取**优先信号**的电容(C)+电阻(R)。SPF 行格式 `*|NET <name> <cap>PF`。
2. **跨 Bank 匹配**：同一 signal_base 在不同 bank（B1/B2/...）的 C/R 对比。
3. **Bank 内配对匹配**：指定信号对（OcNcs↔OcPcs、SanEn2↔SapEn2）在同一 bank 内的 C/R 差。
4. 优先信号 list（B1 例，去 bank 后缀的 base）：EqMsaN / EqN / GrEn / IsoN / NcEnN / OcNcs / OcPcs / SanEn2 / SapEn2 / PhEnA / PhEnB / SecG（12 个 base）。
5. net 命名约定：`<signal_base>_<bank_tag>`，bank_tag 形如 B1/A2。

## assistant 行为（整轮）

- M#1: 试图用 shell-runner 跑 `head/wc` 看 SPF 文件 → profile 需 filePath，失败。
- M#4-5: 查 agent-policy-status，拿到 readableRoots/profiles（python-runner/shell-runner）。
- M#6-9: read_files SPF 路径 → 空（文件不存在）。list_allowed_files `/proj/decqa/V0/ver/pex/zqwu` → ENOENT。
- M#10-17: editor 写 check_path.sh，run_approved_command：发现 `/proj/decqa/V0/ver` 是符号链接 → `/rundata/decqa/V0/ver`；`/proj/decqa/V0_SPF_20261120` 存在。
- M#18-29: 多轮 find_spf*.sh，逐层探 `/rundata/decqa/V0/ver/pex/` → 只有 cynthiaz/haojianh/joeyl/joyeewen/minaliu/shiqishan/yvesye 等用户目录，**无 zqwu**。
- M#30-49: 探 .snapshot/daily-new.* 快照、V0_SPF_20261120/workdir，找 SpineTop → 0 命中。`ls /proj/decqa/V0/ver/pex/zqwu/` → No such file。
- M#50-67: find_spf8..12，列出所有 pex 用户、搜 `*SpineTop*` 全 0 命中。
- M#68: assistant 放弃搜索，ask_question 问用户路径是否正确/能否先按描述造解析脚本。
- M#69: sidecar_sigterm（用户中断/超时），无最终交付。

**整轮 70 msg 全在 find 文件**，没产出任何可复用解析工具。这是典型的「生产路径不可达 + agent 不会转向合成」失败 trace。

## 为何 B 档 synthesized

- 真实 SPF 路径 `/proj/decqa/V0/ver/pex/zqwu/20261117/SpineTop_20261117SPF/SpineTop_20261117SPF.spf.TYP_98_RCC` 在沙箱不可达（ver 符号链接到 /rundata、zqwu 用户目录缺失、SpineTop 全仓 0 命中）。
- 但用户意图**完全清晰可复用**：reduced SPF 格式（`*|NET <name> <cap>PF` 给电容、`*|RES <name> <res>` 给电阻）+ net 命名约定 + 优先信号 list + 配对规则。
- 抽成自包含 bundle（A 集 visible 4 banks B1-B4 全 PF/OHM；B 集 hidden 3 banks B5-B7 **混用 PF/FF 与 OHM/KOHM** 考单位归一化），deliverable 聚焦 SPF 解析+匹配引擎本身。

## case 设计

- **task_id**: EDA-Eval-DesignFlow-SpfPriorityRcMatchProduce-001
- **domain**: eda_other（PEX 寄生提取后处理）
- **档**: B synthesized，produce-task
- **判分**: 18 断言，数据驱动（check 独立解析隐藏 B 复算 expected）+ 反硬编码随机化闸门（注入 K decoy net，必须被忽略且 nets_ignored_count==基线+K）+ 4 negative（empty/noop_print/hardcode_a/delete_core）全 FAIL
- **核心巧思**: 单位归一化（PF/FF→F, OHM/KOHM→Ω，B 混用）+ net 名 base/bank 拆分 + 数据驱动逐 signal×bank C/R 比对 + 跨 bank min/max/delta/ratio + bank 内配对 |Δ| + decoy 注入击穿硬编码

## 选料决策

r1872 fresh-session pool 留的 qny4h/hl7ku/uk5o2/ceahh/mm7rp（pkn004）均弱（FSDB skill/工具开发/高 dup/mc 低/过重）。本轮重探 5 host（pkn003/004/005/plg54/002）找 post-2026-11-30 fresh A-domain session，按 keyword density 排序，scp 4 个小候选（968ks 87KB / i3f3w 113KB / yq4kp 124KB / z3yzi 123KB）peek 首条 user msg。968ks=git 状态（generic）、yq4kp=读 cellview view（需 OA 访问脆弱）、z3yzi=calibre tcl 脚本路径（解释题偏弱）。**i3f3w** 最干净：单意图 SPF RC 提取+匹配，意图完全清晰，agent 失败在路径不可达而非意图模糊，合成自包含 bundle 可忠实还原 → 选定。

fresh-session pool 仍有大量未 claim（pkn003: dxqy0/qbis8/zi986/q8uw9/qhjtu/9sz86/z3yzi/556zu/vyy72；pkn004: dvbx6/sfhtm/10zxq/gqbbt/4k5n0/1ndvc/968ks/mil8r/7n7h6/jw5wn/7bltx/jlltu/yq4kp；pkn005: fbljz/i3f3w/rlkuw/lgwbm/y59kf/3pzp4/onxq5/0jz7y；plg54: 2tvdq/5dy52/s26p0/dyr1j/frtpm/i8255/uppl1/kman6/rm06y/521iq/acgk9/ceahh；pkn002: 1of88/yrfnp/nc1q3/34hou/rxfc2/7ik1m/mwq49/rr4fk 等），下轮可继续。
