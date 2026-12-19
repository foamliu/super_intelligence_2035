# trace_deepread: 1796266786719_6z20l (alieenwu @ hfeg0plg53)

- **user**: alieenwu
- **host**: hfeg0plg53
- **session**: 1796266786719_6z20l (234 msgs, 817KB)
- **domain**: digital (DDR5 ZQ 校准前后仿数据后处理)
- **mc (proxy)**: 234 (fresh session, not in 12-03 13:02 scan summary; mtime > scan)
- **discovered**: r1978 fresh-probe (cutoff 12-03 13:03) on hfeg0plg53/hfeg0plg76 batch

## 真实任务意图
alieenwu 做 DDR5 ZQ 校准的自动化工具链。session 含 10 个 user 任务, 涵盖:
- **U#0**: 从 45 个 corner 的 `pvt.mt0` 提取 12 位 ZQ 校准电压, 归一化判位拼码转十进制, 汇总成 `corner|vvdd|pd_bin|pd_dec|pu_bin|pu_dec` 的 CSV ✅ 完成 (45/45)
- **U#24**: 根据汇总表生成带校准码的 corner 库文件 `.sp` (45 个 `.lib` 段, 命中 ENOSPC)
- 后续: 生成可仿真 `.alter` 并行 45 corner 文件 / 工具介绍文案等

## U#0 核心算法 (本 case 取此子任务)
1. 遍历 corner 子目录 (目录名 `日期_工艺角_温度_电压`, 如 `1202_ttt_25_1.1`)
   - corner 名 = 第 2 段 (ttt/fff/sfs/sss/fss)
   - VVDD = 目录名最后一个落在 0.4~2.0V 的数字
2. 读 `pvt.mt0`: 前 2 行说明, 第 3 行表头 (含 `dzq_pdbit5~0` + `dzq_pubit5~0` 共 12 测量名 + temper/al 等附加列), 第 4 行起数据 (科学计数法)
3. 12 电压分别 / VVDD 归一化, ≥0.5→1, <0.5→0
4. 按 bit5→bit0 (MSB 在前) 拼 6 位二进制, 转十进制
5. 输出 CSV + 终端表; 单 corner 失败跳过不中断; 末尾报告成功数

## agent 交付 (U#0)
- 脚本 `/home/alieenwu/zqdqcode/zqdq_summary.py` (BASE/OUT 硬编码常量, 后续 U#24 改为 full corner key)
- 产出 `zqdq_summary.csv` (45 行, 45/45 OK)
- ref 脚本已取得 (scp), 算法逻辑忠实保留, 改为参数化 (argv base_dir + output_csv)

## case 设计
- **task_id**: EDA-Eval-DesignFlow-ZqCalibCodeExtractProduce-001
- **domain**: digital, **layer**: L1, **judge_layers**: [L0, L1]
- **A (可见)**: `corners_A/` 12 corner 子目录 (按真实 mt0 格式重建, 5 工艺角 × 多 temp/vvdd, 码值忠实)
- **B (隐藏, 内联 check.py)**: 12 valid corner (不同 process/temp/vvdd + 不同码值) + 2 损坏 (1 缺 mt0, 1 仅 2 行 malformed)
- **deliverable**: submit.zip 含 `zqdq_summary.py` (参数化 argv) + `zqdq_summary.csv` (A 上跑出)
- **check**: 14 断言 = A 内容 (①-⑨, 含独立 oracle 反硬编) + B 跨输入 (⑩-⑬, subprocess 跑 SUT 脚本 on B + 损坏跳过) + 3-seed 子集一致性 (⑭)
- **negatives**: hardcode_a (过 A 挂 B⑫) / all_ones (挂 A⑨+B⑫) / header_only (挂 A③) — 全 FAIL
- **自验**: ref check self-test PASS · negative_selftest ALL_FAIL_OK · SKIP_RUN 部署 leak 自检 PASS

## 备注
- 真实生产路径 `/proj/drvqa/V0/workdir/alieenwu/simulation/A_TestBench/3_ZQ/01_ZQTOP/ZLTest/01_Result` 沙箱不可达 + scp permission denied → B 档离线化诚实披露, 附件按真实 mt0 格式重建 (12 corner 精简样本)
- 与 r1972 ZqCircuitStructureExtract-001 (7hxxm/e0024599, ZQ 电路结构讲解) 不同 trace 不同任务 (本 case 是数据提取 produce-task, 非结构讲解), 不构成重复
