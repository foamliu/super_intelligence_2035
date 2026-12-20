# 深读笔记 fw708 (thomasz@hfeg0pkn005, mc98, 131 msgs)

## trace_source
- session: 1795956381917_fw708.messages.json (spice_sim, finesim/Totem-SC EM-IR)
- real path: /rundata/totem/drvsa/IR/20261031/WOWTOP_1C1A_IDD5B_6400_X8_A1/base_view_DDR5TOP/

## 用户意图（原话）
1. "这下面有两个ignore文件，找一下设置ignore的规律，目前已知的是会跟据finesim文件夹下si.inp里的ignore来设定一部分"
2. (给第二个项目 DRGQA) "这是我现在的工作目录，我正在修改ignore，想要参照让你总结的DRVSA的规律来改"
3. "完全按DRVSA规律来"

## assistant 逆向出的 DRVSA 规律
- IGNORE_PROBE_INST.list(154) = auto(90) + vw piece(64)
  - auto (# ignore b2-b31): 取 si.inp 中**未注释**(行首非 `*`)的 `.option finesim_ignore="XIctop.XI_Array16G_..."` 行, **去掉 `XIctop.` 前缀**, 保 si.inp 原序. 粗粒度 `XIatop.*`(整层 array-top) **不进** INST. 被注释的 fine 行(B0/B1)不进. (trace 实测 90 条, 含 XI_m1G_TOP_{Far,Near} + XI_YsDecTop_BL 两类 fine 实例)
  - vw piece (# ignore vw piece, 64): 32 base path (side{T,B}×bg{BGAB,BGBB,BGGB,BGHB}×grp{01,23}×pos{Far,Near}) 各追加 `.XI_m392Meg_V`/`.XI_m392Meg_W` = 64. 纯手工, si.inp 无对应.
- IGNORE_PROBE_SUBCKT.list(34) = 纯手工 cell 名(ESD/PRC/IO/cap 等), 与 si.inp 无直接对应.
- DRGQA 套用: 同规律, 保留/去 `XIctop.` 前缀差异(DRVSA 去, DRGQA 留) — 用户要"完全按 DRVSA" → 去 `XIctop.` 前缀.

## portability 判定
- GOLD/portable: 任务=逆向 si.inp→ignore list 的派生规律 + 写生成器. 输入(si.inp ignore 段)+输出(两份 list)可自包含打包, 不依赖 /rundata 生产树. 命名约定(XIctop.XI_Array16G_*)是规则一部分, 可忠实保留.
- reframe: 给 A 的 si.inp + 两份 list 作样例让 SUT 逆向规律并写 gen_ignore.py(si.inp→两份 list), 隐藏 B(不同 bank 激活)验真.

## 合成产物
- case: EDA-Eval-DesignFlow-FinesimIgnoreRuleProduce-001 (cases/B, spice_sim, [L0,L1])
- A: DRVSA, auto=40(T 全32+B-side BGAB23/BGBB01 Far 8) + vw 64 + SUBCKT 34
- hidden B: auto=34(T 全32+B-side BGAB23 Near 2) + vw 64 + SUBCKT 34 (A/B bank 集合+条数均不同)
- check.py: 12 断言(auto 条数/内容/顺序, vw 64+m392Meg_V/W, XIatop 排除, 注释行排除, XIctop. 前缀剥离, SUBCKT 34 集合, A round-trip, vw 32 base 覆盖)
- selftest: ref PASS + 4 negatives(empty/print/hardcoded-A/delete_core) 全 FAIL ✓
