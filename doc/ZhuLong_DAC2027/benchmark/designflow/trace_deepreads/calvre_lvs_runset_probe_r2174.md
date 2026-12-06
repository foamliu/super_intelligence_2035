# Probe: CalibreLvsRunsetBuilder-001 通病A 牙测试 · r2174

**日期**: 2026-12-06 · **结论**: SKIP（无通病A牙，难度增量≈0）

## 候选性质
- case: `EDA-Eval-DesignFlow-CalibreLvsRunsetBuilder-001` (physical_verify, [L0,L1])
- 候选产出: calibre LVS **runset 配置文件**（Tcl-style `*key: value` 行，填模板缺的 11 个业务 key）
- trace: 1795757723958_2nc86 (felixw@hfeg0pin004, 152 msgs)，真实跑 calibre LVS 到 CORRECT (Job 6076940, Ports 7/7 Nets 9/9 Instances 3/3)
- check.py: pure-Python oracle 重derive 全部 key 值 + anti-hardcode (B 无 and2DSx2) + determinism，无 check_live

## 为何不在 deck-producer 闭合队列
deck-producer 队列（r2172 闭合）覆盖**候选 author SVRF**（emit 完整 deck 文本）。本 case 候选填 **runset 配置 key**（`*lvsXxx`/`*cmnXxx`），非 SVRF 规则 authoring → 未被该队列覆盖 → 本轮 fresh probe。

## .75 calibre v2020.1_36.18 探针（hfhds201）

### 测试设计
- `valid.runset`: 模板 42 行 + 11 个业务 key 填好（placeholder 路径）
- `disc.runset`: = valid + `*lvsBogusInvalidKeyThatDoesNotExist: 999`（虚构 key）+ `*lvsLayoutPaths: ... EXTRA_MALFORMED_TOKEN`（malformed value）
- 命令: `calibre -gui -lvs -batch -runset <file>`

### 结果
| runset | EXIT | 错误 |
|:--|:--|:--|
| valid | 1 | `Rules File /tmp/probe/calibreLVS.rule does not exist.`（runtime 文件缺失）|
| disc  | 1 | `Rules File /tmp/probe/calibreLVS.rule does not exist.`（**同错误**）|

**关键**: disc 含虚构 key + malformed value，calibre **未在 parse 阶段拒绝**——静默忽略未知 key，与 valid 产出**完全相同**的 runtime 错误。

## 判定: SKIP（无通病A牙）
1. **calibre runset parser 远比 SVRF compiler 宽容**: SVRF compiler 对虚构算子报 SYN1（deck-producer 牙真实）；runset parser 对未知 key 静默忽略，不报错。⇒ 候选可 emit oracle-checked key 全对 + 虚构额外 key/malformed value，真 calibre **不拒** → **无牙**。
2. **候选不 author SVRF**: runset 是 config（key:value），非 SVRF 规则。同 r2172 DrcDeckCodegenFromDesc/DrcMetalOptGen skip 判据（候选不 author SVRF → 难度增量≈0）。
3. **real LVS 全跑不可行**: 需真 GDS+CDL+rules 文件（生产路径 `/proj/drgqx/...`，不随题），合成 rules 文件（复杂 SVRF LVS ruleset）工程量大且验证的是 rules 文件非候选产出。
4. **静态 oracle 已充分**: 重derive 全 key + anti-hardcode + determinism，config-key 填充任务的判分本就离线合理。

## 下一轮方向
GDS-producer 子队列待扫：76 static 候选含 `生成/产出/输出 gds` 语义（需进一步过滤掉 plan/audit/report 类，留 candidate 真 write GDS binary 的）。GDS-producer 是已验证有牙向量（calibredrv 拒非法 GDS stream，r2130-r2173 已升级 7 case：GdsStructMergeDedup/YamlToGds/GdsiiLayerWriter/EfuseGdsGen/GdsRectGen/DummyMeas/InvLayoutGen）。
