# trace_deepread: 1796298945041_elmk5 — FineSim .ms 测量文件汇总器

- **trace**: alieenwu @ hfeg0pkn005, session 1796298945041_elmk5, 44 msgs, 2026-12-03 19:5x
- **match_count**: 44 (FineSim .ms 测量文件处理)
- **domain**: eda_other (DDR5 maindrv 后仿数据后处理)
- **case_id**: EDA-Eval-DesignFlow-MsMeasSummarizeProduce-001
- **layer**: L1 (离线 shell+python 复刻)

## 用户真实意图 (U#0 + U#28 原话)

U#0: "写一个【可直接执行的 shell 脚本】（不是 .py 文件），把一个目录下所有 .ms 测量文件汇总成一张整齐的表格。"
- 交付物 = .sh 脚本 (chmod +x, ./直接运行), python 解析逻辑必须内嵌 heredoc, 不许单独 .py
- python3.11 > python3
- 数据目录 /proj/drvqa/V0/workdir/alieenwu/simulation/A_TestBench/1_Maindrv/zqcode/Ron_post_1203_C45_spf, 45 个 .ms 文件 (stimulus_ron.ms0..ms44)
- 脚本存 /home/alieenwu/zqdqcode/maindrv/ 但会被拷到 zqcode/ 下执行 → 数据目录用相对路径 ./Ron_post_1203_C45_spf, 支持 argv[1]
- 输出固定到 /home/alieenwu/zqdqcode/maindrv/ (abs path), 不存在则创建, 失败退回 cwd
- 先读真实 .ms 样本再写解析, 不凭假设
- 遍历 *.ms* (匹配 .ms0/.ms44), 按文件名排序
- 表头取第一个成功解析的, 数据取每个文件最后一行
- 行标识 = 文件名去扩展名
- 损坏文件跳过+打印原因, 不中断
- 打印成功文件数 == .ms 总数
- 两份输出: maindrv_summary.txt (固定列宽对齐) + maindrv_summary.csv (Excel 友好)

U#28 反馈两点 (修订后终态):
1. 字典序致 ms10 排在 ms2 前 → 改**自然排序** (数字部分按数值比较)
2. 列间太挤 → 加 **COL_GAP=4** 列间留白

## .ms 文件真实格式 (从 trace 抓取)

```
$DATA1 SOURCE="FineSim" FMT="1"     # $ 开头说明行
$OPTION MEASFORM=1                   # $ 开头说明行
.TITLE "stimulus_ron corner 0 ..."   # . 开头说明行
rpu_95 rpu_80 rpu_50 rpd_95 rpd_80 rpd_50 temper alter#   # 测量名表头 (8 列)
3.374e+01 3.461e+01 3.779e+01 3.956e+01 3.595e+01 3.051e+01 2.500e+01 1   # 数据行 (科学计数法+整数)
```
- 以 $ 或 . 开头 = 说明行; 第一个非说明行 = 表头; 其后 = 数据行
- 文件名 stimulus_ron.ms0..ms44 (.msN 编号, FineSim 测量输出)
- agent 实测 45 文件格式高度一致

## agent 工具链 (trace)

list_allowed_files → read_files (.ms 样本) → editor (写 maindrv_summary.sh) → run_approved_command (test, shell-runner profile) → 验证 45/45 处理 → read_files (验证输出) → cleanup。

## case 合成 (B档 reframe 诚实离线化)

- 真实生产 /proj 路径沙箱不可达 → 附件 ms_sample_A 精简样本 (12 文件, 与真实格式完全一致)
- 脚本接口泛化: `./maindrv_summary.sh <数据目录> <输出目录>` (双参数, 支持任意路径, 判分用隐藏 B 调用)
- 保留全部真实智力内容: .ms 格式解析 (跳 $/. 说明行 + 表头 + 末行数据) + 自然排序 + 列间留白 + heredoc 内嵌 python + 损坏跳过不中断 + UTF-8 BOM CSV + 成功/总数打印

## 判分设计 (15 断言, 反硬编)

- 隐藏 B: 3 个数据集 (B1=15有效+2损坏, B2=10有效, B3=20有效+1损坏), 各用不同 basename (ron_ary/io_drv/zq_cal) + 不同测量名表头 + 不同文件数 + 不同损坏类型 (mismatch/nodata/empty)
- 独立 oracle: check.py 内重实现 .ms 解析 (跳说明行+表头+末行+自然排序+rowid), 与 SUT 脚本无关
- B1 主判: exit0 + 两件生成 + BOM + 表头 + 行数 + 行序 + cell值(反硬编A) + 损坏不漏 + 成功/总数 + .txt列对齐 + 列间留白≥2
- B2/B3 交叉验证: 不同 basename/header/count, 反硬编 basename/header/count + 自然序尾验证 (ms19 而非 ms9)
- 3 negative: hardcode_a (硬编A表头→B1表头不符) / empty_stub (空文件→无BOM) / first_row (取首行→多行文件值错) 全 FAIL

## 自验

- ref SELFTEST: PASS 15/15
- 3-seed 跨输入: B1/B2/B3 全 PASS (ref 脚本在三个不同数据集上输出全匹配 oracle)
- 3 negative: ALL_NEGATIVES_FAIL_OK (各被不同断言捕获)
- §4.9 (a)空壳 (b)print-only (c)删核心逻辑: 全 FAIL (empty_stub/hardcode_a/first_row 覆盖)
- SKIP_RUN 部署: attachments=['ms_sample_A'] 拷贝 OK, workdir leak 自检通过 (无 check.py/reference/hidden)
- build_jsonl: A 695→696 (case 进入分片)

## 1-trace-1-case 互斥

elmk5 是 alieenwu 的新 trace (与 r1972 7hxxm / r1978 6z20l 不同 session)。任务完全不同: 本 case 是 .ms 测量文件汇总工具, r1972 是 ZQ 电路结构讲解, r1978 是 ZQ 校准码提取。无 sibling 冲突。
