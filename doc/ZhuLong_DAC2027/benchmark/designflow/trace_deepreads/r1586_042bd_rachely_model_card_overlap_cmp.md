# r1586 deepread — rachely / 042bd / V1_HKMG ntn vs ntn_lv 模型卡 toxe+交叠电容对比

**Session**: 1795858929810_042bd.messages.json · rachely @ hfeg0plg94 · mc36 · 87 msgs / 946KB
**Domain**: characterization (B shard) · trace ledger 已 claim+mark

## 用户真实意图
rachely 在做 V1_HKMG 工艺 MOSFET 表征，读 `/home/rachely/model/incFile_V1_HKMG`（22MB / 322271 行 BSIM4 level=77 带 binning 的 .MODEL 卡），问：
1. ntn 与 ntn_lv 的 **toxe 谁大**
2. **交叠电容**（cgdo/cgso/cgsl/cgdl）**谁大**
3. L=64n 时 ntn_lv delay 更大且 PVT gap 更大，L=128n 反过来，**原因**

## assistant 工具链 + 关键产物
- read_files incFile → search_codebase（搜不到，只搜工作区）→ 改 read_files 翻页定位 .MODEL 卡
- 写 parse_ntn.py 多轮：提取 ntn(40 bin)/ntn_lv(161 bin) 的 toxe/dtox/cgdo/cgso/cgsl/cgdl + corner(FF/SS) delta + 结电容(CJS/CJSWS/CJSWGS)
- 数值核实：Cox=23.02 fF/um²，栅电容/交叠占比核算

## 关键数值（真实，from .75 ssh grep）
| 参数 | ntn | ntn_lv |
|---|---|---|
| toxe 基值 | 1.5E-9 (表达式 '(1.5E-9)*(1+dtoxe_ntn*...)') | 1.5E-9 ('1.5E-9*(1+dtoxe_ntn_lv*...)') → **相同** |
| dtox | 3.727E-11 | 3.047E-11 |
| cgdo/cgso | 1.447E-10 | 1.792E-10 → **ntn_lv 大 +23.8%** |
| cgsl/cgdl (bin1) | 0 | 9.408E-13 → ntn_lv 非零 |
| cgsl/cgdl (bin2) | 0 | -4.0E-16 (跨 bin 不同) |

ntn 卡: 16644+ (ntn.1~ntn.40)，ntn_lv 卡: 46804+ (161 bin)。corner delta 段: MOS_FF@5331 / MOS_SS@6377。

## reframe（判分有牙化）
用户原意=explain-why Q&A（解释类判分无牙）。reframe 为 **spec-driven BSIM4 模型卡 toxe+交叠电容比较器 produce**：
- 输入 model_card.inc + spec.json → 解析 .MODEL 卡前缀 ntn/ntn_lv 的所有 bin
- 按提取规则抽 toxe/dtox/cgdo/cgso/cgsl/cgdl **基值**（表达式前导有符号数字）
- 产 comparison_report.json：每前缀 bin_count/bins/params{first_card_value+distinct_values} + comparisons{toxe_equal/toxe_first_ntn[_ntn_lv]/cgdo_larger/cgdo_delta_pct/cgso_larger/cgsl_larger/overlap_total_larger}

## A/B 隔离（anti-hardcode）
- **visible A** = 真实 V1_HKMG 子集(2 ntn bin + 2 ntn_lv bin)：toxe_equal=True，cgdo_larger=ntn_lv，cgsl_larger=ntn_lv，overlap_total_larger=ntn_lv
- **hidden B** = 翻转值：ntn_lv toxe=1.6E-9(≠)→toxe_equal=False；ntn cgdo 1.9E-10 > ntn_lv 1.5E-10→cgdo_larger/cgso_larger/cgsl_larger/overlap_total_larger 全翻 ntn；ntn_lv cgsl 跨 bin [-1E-15, 2E-13](异 A)
- 硬编码 A 结论 → 条件 g/i/k/l/m 全 FAIL

## check.py
15 断言独立重解析 B（自包含解析器，不读 reference）：a)script b)report dict+keys c)ntn bin_count d)ntn_lv bin_count e)ntn toxe f)ntn_lv toxe g)toxe_equal h)cgdo both i)cgdo_larger j)cgdo_delta_pct k)cgso_larger l)cgsl_larger m)overlap_total_larger n)ntn_lv cgsl distinct o)确定性字节一致。

negative_selftest: REF PASS + 4 neg(empty/print_only/hardcode_a/core_deleted)全 FAIL 4 distinct first-fail(b-not-written / b-not-dict / f-toxe-ntn_lv / l-cgsl_larger)。§4.9 trio 全 FAIL。

## 自验
SKIP_RUN=1 build pipeline OK: B.jsonl 650→651 case, attachments{prompt.txt,spec.json,model_card.inc} copied, workdir clean 无 leak, infra_fail=0 hook_blocks=0. 3-way sha sync(disk==JSON.test==meta ff43e04e). L1 静态判分无 .75 真跑。eda_flow open_session r1586 秒级 + ssh hfeg0plg94 peek 4 候(选 042bd) + cat trace 946KB + cat incFile 22MB RC=0 + close_session cleaned.

## peek 记录（本轮 6 peek，§止损续）
fresh_B_spice_r1584.tsv 31 FRESH 中按 spice_score 排序 peek 6: gx0jr(jinhaoli bashrc-debug 非B) / 827bk(carlhe LSF集群分析 非B) / 042bd(rachely 模型卡表征 GOLD B) / uzvua(lucaslu skill-creator 非B) / nakpz(yohannw get_user_info.py 代码阅读 非B) / +1。1 GOLD(042bd) 落 case。
