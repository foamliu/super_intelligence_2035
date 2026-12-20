# Deepread — 91zh8 (alexli P2S DQ duty/trtf 优化)

- session: `1794877815851_91zh8.messages.json`, alexli@hfeg0plg101, mc118, 952 msgs / 2.4MB
- domain: schematic_netlist (finesim 后仿 .mt0 解析)
- 关键词: netlist:269 pex:71 transistor:55 schematic:52 cmos:48 .cdl:21

## 用户真实意图

alexli 在做 P2S（并行转串行）DQ 发送器输出级的 duty/边沿优化：
- 用 finesim 跑后仿，`bsub -q fqueue3` 提交多 PVT 角（TT/SS/FF/SF/FS × RT/LT/HT）扫描
- 调输出级/predriver/4相位数据级 MOS 尺寸倍率
- 规格：duty ∈ 50%±2%（[48,52]%），tr/tf < 0.2·UI（UI=93.747ps → 18.7494ps）
- finesim 输出 `.mt0`，他写 Python 解析 .mt0 逐角判 PASS/FAIL

## 工具链

- LSF bsub 提交 → finesim 多 .alter 角 → .mt0 测量输出
- agent 写 _parse_cands10.py / _parse11.py / _parse12.py / _final_check.py 解析 .mt0
- .mt0 格式: 表头行(空白+t1开头)含列 `t1 alter# duty_pup duty_pdn pu_tr pu_tf pd_tr pd_tf`；数据行数字开头；`alter#` 1-based 映射 CORNER_ORDER；duty 是小数×100→%，tr/tf 是秒×1e12→ps
- 判定: duty∈[48,52]% & max(tr,tf)<=0.2*UI

## 优化历程（batch10-13 + symM18/M20 + 2x2 因子）

- 经多批次扫描定位 SS_HT PUP rise ↔ SF_LT duty 物理冲突 Pareto 边界
- 选型 z_puP17（SS_HT pu_tr=19.6 仍超 18.75，但最接近，是 4 角可达最优）
- 后转 symM18（输出级对称×1.8，规则合规）全 17 角
- 最终定位：展布在数据级 p0 就形成（SF_LT p0=53.3 / FS_LT p0=43.8），输出级补不回

## reframe（msg 112-129）

用户「请把最优配置和达标的完整check发我吧」→ agent 写 `_final_check.py`：
解析 .mt0 → 逐角逐指标 PASS/FAIL 报告。这是干净的 produce-task：
reframe 为 candidate.py 读 .mt0 + spec.json → 结构化 JSON 达标报告。

## A/B 设计

- A(可见): mt0_A.mt0 = z_puP17 4角(TT_RT/SS_HT/SF_LT/FF_HT)，SS_HT trtf fail → overall fail；spec_A.json
- B(hidden): mt0_B_pass.mt0 = symM18 6角全pass；mt0_B_fail.mt0 = SF_LT duty fail(52.4/47.8) + FS_LT duty+trtf fail(45.5/19.0)；mt0_B_extra.mt0 = 全角全指标超规(反 always-pass)；spec_B.json 6角
- B 与 A: 角数(6 vs 4)、角名、duty/tr 数值全不相交 → 防硬编码

## 与已有 case 区别

- CdlExportPostCheckProduce-001: CDL 网表结构性完整性审计（pin-add/inh_ 残留）
- CdlInhPowerDiagProduce-001: inh_ 残留根因诊断
- 本案: finesim .mt0 测量输出解析 + 多角 spec 合规判定（duty/trtf 物理量阈值）
- 输入格式(.mt0 数值表)、判定对象(物理量阈值 vs 结构)、领域工具(finesim vs pyAether CDL)全不同
