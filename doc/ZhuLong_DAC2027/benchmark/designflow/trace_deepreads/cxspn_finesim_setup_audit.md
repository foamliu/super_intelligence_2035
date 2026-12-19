# trace_deepread: cxspn — finesim setup 三 corner control 差异 + patch netlist 作用

- **session**: 1796102476301_cxspn
- **user/host**: nakolax @ hfeg0pkn003
- **agent**: lead Act mode w/ agent-policy-engine
- **size**: 21 msgs / 92288 bytes
- **match_count**: 130 (scan 041358)
- **path**: `/home/nakolax/.cline/data/sessions/1796102476301_cxspn/1796102476301_cxspn.messages.json` (note: cxspn is a *directory* containing the .json/.messages.json pair, not a flat file — autofs on /home/* needs `ls /home/*/.cline/...` glob to trigger mount, exact-path access flaky)

## 用户意图（4 问，单意图簇：理解 finesim setup 结构）
1. `/proj/drgqx/V0/setup/sim/sim_setup/Control/` 下 `control.finesim_promd_spfba_new` / `_forceFF` / `_forceSS-40` 这三个有啥区别
2. control 里 `.option finesim_ignore = "XIctop.XI_Channel.XI_BnkGTopX4_Bot.XI_BnkGTopX4_gut.XI_BnkGTop_AC" **BG2/C` 和 `.include "/home/coverage/DDR5/DRGQA/sim_setup/Netlist/bnktop_net_connect_BG2.sp"` 这两个是干什么
3. `bnktop_net_connect_BG2.sp` 这个文件具体作用
4. `array_net_connect_BK17.sp` 这个文件干什么

## assistant 工具链
- list_allowed_files /proj/drgqx/V0/setup/sim/sim_setup/Control (列目录，发现一批 control.finesim_promd_spfba_* symlink + 真实文件)
- read_files 三个 control 文件 → 逐行对比
- read_files force_FF / force_SS-40_1121 / force_RmwEqIo (ENOENT, 不可访问)
- read_files bnktop_net_connect_BG2.sp + array_net_connect_BK17.sp
- search_codebase "bnktop_net_connect_BG2" / "XI_BnkGTop_AC" / "BnkGTopX4" (无结果)

## 结论（assistant 给出，正确且清晰）
**三 control 差异**：95% 相同。
- `new` = 基准（TT corner），无 corner force include，无 spicemd 降级，无 convlevel，末尾 stimulus 仅 `force_RmwEqIo`。
- `forceFF` = FF corner 版：多 2 个 `.option finesim_mode = "<mod>:spicemd"`（D_ColRed1V2_4of8、IO_DrvAll 降到 spicemd 精度）+ `.option primesim_convlevel = 3`（FF corner 易不收敛）+ 末尾 `.inc force_FF`。
- `forceSS-40` = SS -40°C corner 版：主体与 new 一致，仅末尾 `.inc force_SS-40_1121`。
- `new` 是 symlink，forceFF/forceSS-40 是真实文件。

**bnktop_net_connect_BG2.sp** = BG2 bank-top 模拟核被 `finesim_ignore` 移除后的"补丁网表"：
- 4 个 PWL 电压源 force BG2 模拟核控制 net（BnkActiveN_BGac 80ns 后撤销；SRdFlgDbi/RdEnBGEOv/RdDbiRcvEn 全程 pvss=读路径关）。
- 一批 `*.connect` 注释掉（早期调试绑线，禁用）。
- 与那行 `finesim_ignore XI_BnkGTop_AC **BG2/C` 成对使用：ignore 负责把块拿掉，这个文件收拾边界。

**array_net_connect_BK17.sp** = BK17 阵列"补线"文件：
- 12 条 `.connect` 把 `XI_Array1G_Top_Near.<sig>Bot` 与 `XI_Array2G_BGGB01.<sig>_B0In` 短接（BL/SA/GIDL 控制信号：cm0_ro_BLComEn/EqOff、cm0_ts_SaEODis<1:0>、cm1_ro_ActNegPwrDis、cm1_ro_Sahv2vccDisN<1:0>、fnGidlMode/fnGidl、cm0_ro_PhNCtrl、SecEODisN<1:0>）。
- 修复 netlist 裁剪（ignore/SPF 分块）后丢失的跨层级控制信号连接。

**两 patch 对比**：bnktop=V源 force（块没了只能强加电平）；array=.connect 短接（两级 net 都在只是断了线）。

## 为何 B 档
真实 `/proj/drgqx/...` + `/home/coverage/DDR5/DRGQA/...` 生产路径不可沙箱复现（NFS 生产路径 + 专有 DRGQA netlist 树 + finesim 商业工具）。但 setup 结构清晰可复用（control.finesim_<proj>_<corner> 三 corner 变体 + force_* include + Netlist/ 下 PWL-force patch + .connect patch + .option finesim_ignore **<tag> / .include **<role> 标签约定）→ 抽成自包含 bundle，deliverable 聚焦 finesim setup 自动审计引擎。

## 合成 case
- task_id: EDA-Eval-DesignFlow-FinesimSetupAuditProduce-001
- domain: eda_other
- deliverable: `finesim_setup_audit.py <bundle_root>` → JSON（7 顶层键：bundle_root/control_files/control_diff/patch_netlists/patch_pairing/patch_comparison/deterministic）
- A 集 visible: promd_spfba new/forceFF/forceSS-40 + BG2/BK17
- B 集 hidden: prohd_xfhb new/forceFS/forceTT85 + BG4/BK23（每维不同）
- 14 断言数据驱动 + 反硬编码 K 注入闸门（.connect + PWL 源）+ 4 negative 全 FAIL
- 详见 daily_A_2026-12-02.md §r1875
