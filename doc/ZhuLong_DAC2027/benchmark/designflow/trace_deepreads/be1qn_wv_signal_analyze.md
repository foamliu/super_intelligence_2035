# deepread: be1qn — waveview-fsdb-readerV2-2 skill 口径一致性修复

- **session**: 1795589887527_be1qn.messages.json (75 msgs)
- **user/host**: e0039602 @ hfeg0pkn003
- **mc**: 121 (waveview:603/analog:53/synopsys:46/rtl:18/pyaether:7/aether:6/drc:4/netlist:2)
- **domain**: waveform (D shard, pure D-pure ratio 0.91)
- **case produced**: EDA-Eval-DesignFlow-WvSigAnalyzeProduce-001 (L1 离线 reframe, 15 断言)

## 项目是什么
Claude Skill `waveview-fsdb-readerV2-2`（目录形式），从 Synopsys finesim 产生的 `.fsdb`
波形里用 WaveView ACE Tcl 后端 `wv -ace_no_gui`（比 fscript 快 ~16x）逐信号读采样点
并分析，输出报告。两个核心文件：`SKILL.md` + `waveview-fsdb-readerV2-2.py`（CLI）。
V2.2 在 V2 基础上新增：高低电平时长统计 + 25%/75% 上升下降沿时间 + bus 展开。
底层依赖个人目录 `~/Documents/waveview-fsdb-reader/waveview_fsdb_reader.py`（常量/
normalize_sig_name/parse_wv_table/parse_time_str/WaveViewReader 类）。

## 用户三个真实意图
1. **U#0** 读项目：讲清在做什么/有什么问题/依赖哪些文件。
2. **U#24** 修复对外部代码库的依赖 + 把 skill 改成「无论打包到什么目录都可执行」的
   自包含单文件；并通俗解释「口径不一致」bug。U#32「一起修了吧」、U#41/54「继续」。
3. **U#49** 机器相关常量改「环境变量覆盖 → 自动探测 → 默认兜底」三级自适应；需用户
   提供的项写进 SKILL.md。

## 核心 bug = 口径不一致（本 case 的判分牙齿来源）
- `analyze_signal` 数字分支：边沿/脉冲计数 `detect_edges(pts, thresh)` / `detect_pulses(pts, thresh)`
  用**写死绝对阈值 thresh=0.25V**；而高低电平时长 `level_durations(pts, mid)` 用**自动推导 mid**。
- 对非 0/1V 数字信号（如 LOW=0.4V/HIGH=1.4V）：信号电压始终 ≥0.4V、从没低于 0.25V
  → 计数报告 **0 个边沿**，但时长却数出几十段高/低电平 → 自相矛盾。
- **修复**：计数也改用自动推导的 `mid = v_low + 0.5*swing`（v_low/v_high = 最低/最高
  10% 采样点中位数），让计数、时长、沿时间三把尺子统一。验证：非 0/1V 信号修复后
  80 边沿（40 rising/40 falling）、40 脉冲，三口径一致。

## 关键算法（reframe 忠实复刻）
- `detect_signal_type`: swing<dthresh→digital；否则看近 v_min/v_max(5% swing 内)采样占比，
  两者均 ≥5% → digital，否则 analog（模拟信号只驻留一端）。
- `reference_levels`: v_low/v_high = 最低/最高 round(n*0.10) 个采样值的中位数。
- `crossing_times(level, up)`: 线性插值穿越时刻。
- 数字报告：mid/v25/v75、n_rising/n_falling/n_edges/n_pulses、high/low_pulses+stats、
  rise/fall_transitions(25%↔75% swing)+stats。
- 模拟报告：stats(n_points/t_start/t_end/duration/v_min/v_max/v_mean/v_min_at/v_max_at/first/last)
  + zero_crossings(线性插值, rising/falling) + n_zero_crossings。

## reframe 手法（同 r2061/r2064/r2065 模式）
生产 `.fsdb` + `wv` 二进制（/apps/synopsys/SRB/wv/T-2022.06-SP1）SUT 沙箱不可达 →
提供**预提取采样点 JSON** `{"signals": {name: [[t,v],...]}}`（时间单位 ns 保证采样时刻
distinct）。SUT 产纯标准库 `wv_signal_analyze.py <samples.json>` 读采样点做同款分析，
stdout 输出报告 JSON。口径一致性是核心判分牙齿。

## A/B 实例
- **A**（给 SUT，4 信号）：clk_200m(0/1V 时钟 4 周期) / data_dq(0/1.2V 数据) /
  ctrl_lv(0.4/1.4V 数字=口径 bug 触发类) / iwrite_cur(模拟, -0.5V 静默 +5V 尖峰×3, 6 zc)。
- **B**（hidden，3 信号，名字/电压/计数全异）：dqs_t(0/1.5V 时钟 5 周期, ne=10) /
  se_en(0.3/1.1V 数字, ne=8, 从不 <0.25V → 写死阈值解报 0 边沿 FAIL) /
  iread_cur(模拟, -0.8V 静默 +6V 尖峰×4, 8 zc)。B-only token 与 A 完全不相交。

## 判分（15 独立断言，独立 oracle 从 B 采样重算）
a zip+script+合法JSON ②3 B 信号齐全 ③dqs_t=digital ④dqs_t v_low/v_high/mid=oracle
⑤dqs_t nr/nf=oracle(mid 交叉) ⑥dqs_t ne==nr+nf ⑦dqs_t np=oracle ⑧se_en=digital(非0/1V)
⑨se_en vlevels=oracle ⑩**se_en ne=oracle 且>0(口径一致性, 写死0.25V→0→FAIL)** ⑪se_en nr/nf
⑫iread_cur=analog ⑬iread_cur nzc/vmin/vmax/vmean=oracle ⑭反硬编码A(输出不含 A 信号名)
⑮3-seed 确定性(打乱信号+采样点顺序, 须按时间排序, 归一化 md5 一致)。
3 neg 全 FAIL：empty_shell(a) / hardcode_a(b, 输出 A 信号名) / thresh_bug(j, 写死0.25V→se_en 0 边沿)。

## 自验
negative_selftest ALL GOOD（gold PASS + 3neg FAIL 各命中独立断言）；
SKIP_RUN=1 green（D jsonl 746→746 无碰撞, attachments samples_A.json 复制 OK, workdir clean
无 leak, infra_fail=0, verdict=FAIL 仅因 SKIP_RUN cline 未产出 submit.zip 非判分失败）；
test_sha256 abf8a408... 同步 (disk==JSON)；eda_flow session 已 close。
